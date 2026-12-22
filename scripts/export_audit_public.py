#!/usr/bin/env python3
"""Export public audit bundle for the monograph (main queue only).

Includes Luna/Terra/Sol under results/main and aggregated docs/data.
Excludes hydrogen and other post-freeze observational cohorts, private oracle
tests, workspaces, and credentials.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "audit_public"
RESULTS = ROOT / "results" / "main"
MONO_CONF = ROOT.parent / "monografia" / "conferencia"
DATA = ROOT / "docs" / "data"
CONFIG = ROOT / "config"

DATA_FILES = (
    "main_confirmatory_glmm.json",
    "main_luna_units.csv",
    "main_luna_units.json",
    "main_luna_aggregates.json",
    "main_terra_units.csv",
    "main_terra_units.json",
    "main_terra_aggregates.json",
    "main_sol_units.csv",
    "main_sol_units.json",
    "main_sol_aggregates.json",
    "methodological_units.csv",
    "methodological_units.json",
    "methodological_aggregates.json",
)

CONFIG_FILES = (
    "main_sample_freeze_v1.0.json",
    "main_experiment.json",
    "models.json",
)

HOME_PREFIX_RE = re.compile(r"/home/[^/]+/Github/Pessoal/Tcc/piloto_tcc_agentes")


def _redact_obj(obj):
    if isinstance(obj, str):
        return HOME_PREFIX_RE.sub("${PILOT_ROOT}", obj)
    if isinstance(obj, list):
        return [_redact_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _redact_obj(v) for k, v in obj.items()}
    return obj


def _slim_phase(phase: dict) -> dict:
    slim = {
        "phase": phase.get("phase"),
        "status": phase.get("status"),
        "tool_call_count": len(phase.get("tool_calls") or []),
    }
    if phase.get("cost") is not None:
        slim["cost"] = phase["cost"]
    if phase.get("usage") is not None:
        slim["usage"] = phase["usage"]
    return slim


def _slim_record(record: dict, run_dir: str) -> dict:
    keys = [
        "schema_version",
        "run_id",
        "case_id",
        "condition",
        "context",
        "orchestration",
        "repetition",
        "model_id",
        "model_label",
        "model_params",
        "status",
        "experimental_unit_status",
        "started_at",
        "finished_at",
        "service_total_tokens",
        "sdk_total_tokens",
        "total_tokens",
        "total_cost",
        "cursor_sdk_version",
        "harness_git_commit",
        "harness_git_dirty",
        "prompts_sha256",
        "models_config_sha256",
        "experiment_config_sha256",
        "protocol_complete",
        "analysis_inclusion",
        "evaluation",
        "generated_test_files",
        "modified_outside_tests",
        "cancelled_at_phase",
        "budget_exceeded",
    ]
    slim = {k: record[k] for k in keys if k in record}
    slim["result_dir"] = run_dir
    slim["phases"] = [_slim_phase(p) for p in record.get("phases") or []]
    return _redact_obj(slim)


def export_records() -> int:
    dest = OUT / "records_slim"
    dest.mkdir(parents=True, exist_ok=True)
    count = 0
    for path in sorted(RESULTS.glob("*/record.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        run_dir = path.parent.name
        out_path = dest / f"{run_dir}.json"
        out_path.write_text(
            json.dumps(_slim_record(raw, run_dir), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        count += 1
    return count


def copy_static() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "data").mkdir(exist_ok=True)
    (OUT / "config_snapshot").mkdir(exist_ok=True)

    for name in DATA_FILES:
        src = DATA / name
        if src.is_file():
            shutil.copy2(src, OUT / "data" / name)

    for name in CONFIG_FILES:
        src = CONFIG / name
        if src.is_file():
            shutil.copy2(src, OUT / "config_snapshot" / name)

    for name in ("execucoes.csv", "conferir.py"):
        src = MONO_CONF / name
        if src.is_file():
            shutil.copy2(src, OUT / name)


def write_manifest(record_count: int) -> None:
    manifest = {
        "schema_version": 1,
        "release_tag": "monografia-dados-auditados-v1.0",
        "scope": "Fila principal confirmatória e bloco Sol na monografia (30 casos, modelos Luna, Terra e Sol).",
        "excluded": [
            "Testes privados de referência (cases/private/oracles e test_*.py)",
            "workspaces/",
            "artifacts/",
            "Credenciais e arquivos .env",
            "Cohorts observacionais posteriores (Hydrogen, Kimi/GLM/Grok/Composer em results/* fora de main/)",
        ],
        "record_slim_count": record_count,
        "conferencia_execucoes_rows": 716,
        "paths": {
            "conferencia": "execucoes.csv + conferir.py",
            "aggregates": "data/",
            "freeze_and_queue": "config_snapshot/",
            "execution_records": "records_slim/",
        },
    }
    (OUT / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    n = export_records()
    copy_static()
    write_manifest(n)
    print(f"exported {n} slim records to {OUT}")


if __name__ == "__main__":
    main()