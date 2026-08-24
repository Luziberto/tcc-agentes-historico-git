from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .domain import (
    Condition,
    DockerConfig,
    ExperimentConfig,
    ModelConfig,
    OracleCase,
    ProjectPaths,
    PublicCase,
)


class ConfigurationError(ValueError):
    pass


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigurationError(f"Arquivo não encontrado: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigurationError(f"JSON inválido em {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ConfigurationError(f"A raiz de {path} deve ser um objeto JSON")
    return value


def load_experiment(paths: ProjectPaths, config_path: Path | None = None) -> ExperimentConfig:
    raw = _read_json(config_path or paths.experiment_config)
    if raw.get("schema_version") != 1:
        raise ConfigurationError("schema_version de experiment.json deve ser 1")
    docker_raw = raw["docker"]
    docker = DockerConfig(
        network=str(docker_raw.get("network", "none")),
        cpus=float(docker_raw.get("cpus", 1.0)),
        memory=str(docker_raw.get("memory", "1g")),
        pids_limit=int(docker_raw.get("pids_limit", 128)),
        timeout_seconds=int(docker_raw.get("timeout_seconds", 180)),
        read_only_root=bool(docker_raw.get("read_only_root", True)),
    )
    conditions: dict[str, Condition] = {}
    for code, item in raw["conditions"].items():
        orchestration = item["orchestration"]
        context = item["context"]
        if orchestration not in {"single", "multi"}:
            raise ConfigurationError(f"Orquestração inválida em {code}: {orchestration}")
        if context not in {"snapshot", "history"}:
            raise ConfigurationError(f"Contexto inválido em {code}: {context}")
        conditions[code] = Condition(code, orchestration, context)
    if set(conditions) != {"A", "B", "C", "D"}:
        raise ConfigurationError("As condições devem ser exatamente A, B, C e D")
    return ExperimentConfig(
        seed=int(raw["seed"]),
        generated_tests_dir=str(raw["generated_tests_dir"]),
        results_dir=str(raw["results_dir"]),
        workspaces_dir=str(raw["workspaces_dir"]),
        reports_word_limit=int(raw["reports_word_limit"]),
        max_phases_per_job=int(raw["max_phases_per_job"]),
        max_raw_cost_usd_per_job=float(raw["max_raw_cost_usd_per_job"]),
        pilot_raw_cost_cap_usd=float(raw["pilot_raw_cost_cap_usd"]),
        credit_reserve_usd=float(raw["credit_reserve_usd"]),
        docker=docker,
        conditions=conditions,
    )


def load_models(paths: ProjectPaths) -> dict[str, ModelConfig]:
    raw = _read_json(paths.models_config)
    result: dict[str, ModelConfig] = {}
    for item in raw.get("models", []):
        model = ModelConfig(
            label=str(item["label"]),
            model_id=str(item["model_id"]),
            params={str(k): str(v) for k, v in item.get("params", {}).items()},
            enabled=bool(item.get("enabled", False)),
            use=str(item.get("use", "")),
        )
        if model.label in result:
            raise ConfigurationError(f"Modelo duplicado: {model.label}")
        result[model.label] = model
    if not result:
        raise ConfigurationError("Nenhum modelo foi configurado")
    return result


def load_public_cases(paths: ProjectPaths) -> dict[str, PublicCase]:
    raw = _read_json(paths.public_cases)
    result: dict[str, PublicCase] = {}
    for item in raw.get("cases", []):
        case = PublicCase(
            id=str(item["id"]),
            language=str(item["language"]),
            source_dataset=str(item["source_dataset"]),
            enabled=bool(item.get("enabled", False)),
            counts_toward_article=bool(item.get("counts_toward_article", False)),
            generated_tests_dir=str(item["generated_tests_dir"]),
            vulnerable_image=str(item["vulnerable_image"]),
            fixed_image=str(item["fixed_image"]),
            test_command=tuple(str(v) for v in item["test_command"]),
            task=str(item["task"]),
        )
        if case.id in result:
            raise ConfigurationError(f"Caso público duplicado: {case.id}")
        if not case.test_command:
            raise ConfigurationError(f"Caso {case.id} não possui comando de teste")
        result[case.id] = case
    return result


def load_oracles(paths: ProjectPaths) -> dict[str, OracleCase]:
    raw = _read_json(paths.private_oracles)
    result: dict[str, OracleCase] = {}
    for item in raw.get("cases", []):
        upstream = Path(str(item["upstream_repo"]))
        if not upstream.is_absolute():
            upstream = paths.root / upstream
        case = OracleCase(
            id=str(item["id"]),
            upstream_repo=upstream.resolve(),
            vulnerable_commit=str(item["vulnerable_commit"]),
            fixed_commit=str(item["fixed_commit"]),
            vulnerability_id=str(item.get("vulnerability_id", "")),
            expected_cwe=str(item.get("expected_cwe", "")),
            oracle_notes=str(item.get("oracle_notes", "")),
        )
        if case.id in result:
            raise ConfigurationError(f"Oráculo duplicado: {case.id}")
        result[case.id] = case
    return result


def select(mapping: dict[str, Any], key: str, kind: str) -> Any:
    try:
        return mapping[key]
    except KeyError as exc:
        options = ", ".join(sorted(mapping)) or "nenhum"
        raise ConfigurationError(f"{kind} desconhecido: {key}. Opções: {options}") from exc

