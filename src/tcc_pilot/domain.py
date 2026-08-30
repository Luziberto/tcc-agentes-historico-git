from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

ContextKind = Literal["snapshot", "history"]
OrchestrationKind = Literal["single", "multi"]


@dataclass(frozen=True)
class Condition:
    code: str
    orchestration: OrchestrationKind
    context: ContextKind


@dataclass(frozen=True)
class DockerConfig:
    network: str = "none"
    cpus: float = 1.0
    memory: str = "1g"
    pids_limit: int = 128
    timeout_seconds: int = 180
    read_only_root: bool = True


@dataclass(frozen=True)
class ExperimentConfig:
    seed: int
    generated_tests_dir: str
    results_dir: str
    workspaces_dir: str
    reports_word_limit: int
    max_phases_per_job: int
    max_raw_cost_usd_per_job: float
    pilot_raw_cost_cap_usd: float
    credit_reserve_usd: float
    docker: DockerConfig
    conditions: dict[str, Condition]


@dataclass(frozen=True)
class ModelConfig:
    label: str
    model_id: str
    params: dict[str, str] = field(default_factory=dict)
    enabled: bool = False
    use: str = ""

    @property
    def configured(self) -> bool:
        return bool(self.model_id) and not self.model_id.startswith("REPLACE_")


@dataclass(frozen=True)
class PublicCase:
    id: str
    language: str
    source_dataset: str
    enabled: bool
    counts_toward_article: bool
    generated_tests_dir: str
    vulnerable_image: str
    fixed_image: str
    test_command: tuple[str, ...]
    task: str


@dataclass(frozen=True)
class OracleCase:
    id: str
    upstream_repo: Path
    vulnerable_commit: str
    fixed_commit: str
    vulnerability_id: str = ""
    expected_cwe: str = ""
    oracle_notes: str = ""


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @property
    def experiment_config(self) -> Path:
        return self.root / "config" / "experiment.json"

    @property
    def main_experiment_config(self) -> Path:
        return self.root / "config" / "main_experiment.json"

    @property
    def models_config(self) -> Path:
        return self.root / "config" / "models.json"

    @property
    def public_cases(self) -> Path:
        return self.root / "cases" / "public" / "cases.json"

    @property
    def private_oracles(self) -> Path:
        return self.root / "cases" / "private" / "oracles.json"

    @property
    def prompts(self) -> Path:
        return self.root / "prompts"

    @property
    def upstream(self) -> Path:
        return self.root / "upstream"

    @property
    def images(self) -> Path:
        return self.root / "images"

    @property
    def artifacts(self) -> Path:
        return self.root / "artifacts"


JsonObject = dict[str, Any]

