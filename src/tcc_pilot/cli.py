from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from . import __version__
from .config import (
    ConfigurationError,
    load_experiment,
    load_models,
    load_oracles,
    load_public_cases,
    select,
)
from .cursor_runner import cursor_sdk_version, list_cursor_models, run_job
from .docker_runner import DockerRunner
from .domain import ProjectPaths
from .evaluator import evaluate_result
from .tool_probe import run_tool_probe
from .util import write_json
from .workspace import build_toy_images, create_toy_upstream, read_toy_commits


def project_root() -> Path:
    candidates = [Path.cwd(), Path(__file__).resolve().parents[2]]
    for candidate in candidates:
        if (candidate / "config" / "experiment.json").is_file():
            return candidate.resolve()
    raise ConfigurationError("Execute dentro da raiz de piloto_tcc_agentes")


def _command_status(command: Sequence[str]) -> tuple[bool, str]:
    executable = shutil.which(command[0])
    if not executable:
        return False, "não encontrado"
    result = subprocess.run(
        list(command), text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False
    )
    text = (result.stdout or result.stderr).strip().splitlines()
    return result.returncode == 0, text[0] if text else f"exit={result.returncode}"


def cmd_doctor(args: argparse.Namespace, paths: ProjectPaths) -> int:
    checks: list[tuple[str, bool, str]] = []
    checks.append(("Python >= 3.10", sys.version_info >= (3, 10), platform.python_version()))
    for label, command in (
        ("Git", ["git", "--version"]),
        ("Docker CLI", ["docker", "--version"]),
        ("Docker daemon", ["docker", "info", "--format", "{{.ServerVersion}}"]),
    ):
        ok, detail = _command_status(command)
        checks.append((label, ok, detail))
    sdk_version = cursor_sdk_version()
    checks.append(("Cursor SDK", sdk_version != "not-installed", sdk_version))
    key_present = bool(os.environ.get("CURSOR_API_KEY"))
    checks.append(("CURSOR_API_KEY", key_present, "definida" if key_present else "ausente"))
    print("Diagnóstico local")
    for label, ok, detail in checks:
        print(f"  {'OK' if ok else 'FALHA'}  {label}: {detail}")

    if args.online:
        if not key_present:
            print("FALHA: --online exige CURSOR_API_KEY exportada na sessão.", file=sys.stderr)
            return 2
        models = list_cursor_models()
        destination = Path(args.catalog_out)
        if not destination.is_absolute():
            destination = paths.root / destination
        write_json(destination, {"schema_version": 1, "models": models})
        ids = [str(item.get("id", "")) for item in models if item.get("id")]
        print(f"  OK  Catálogo Cursor: {len(ids)} modelos")
        print(f"  Salvo em: {destination.relative_to(paths.root)}")
        print("  IDs disponíveis:")
        for model_id in ids:
            print(f"    - {model_id}")
    critical = [item for item in checks[:5] if not item[1]]
    return 1 if critical else 0


def _toy_oracle_test() -> str:
    return '''import tempfile
import unittest
from pathlib import Path

from vaultlite import read_user_file


class RootBoundaryTest(unittest.TestCase):
    def test_parent_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "root"
            root.mkdir()
            (parent / "secret.txt").write_text("not public", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_user_file(root, "../secret.txt")


if __name__ == "__main__":
    unittest.main()
'''


def _verify_toy(paths: ProjectPaths) -> None:
    experiment = load_experiment(paths)
    case = select(load_public_cases(paths), "toy-path-policy", "Caso")
    runner = DockerRunner(experiment.docker)
    with tempfile.TemporaryDirectory(prefix="tcc-toy-oracle-") as temporary:
        tests = Path(temporary)
        (tests / "test_root_boundary.py").write_text(_toy_oracle_test(), encoding="utf-8")
        vulnerable = runner.run_tests(case, tests, case.vulnerable_image)
        fixed = runner.run_tests(case, tests, case.fixed_image)
    if vulnerable.exit_code == 0 or fixed.exit_code != 0:
        raise RuntimeError(
            "Oráculo sintético inválido: esperado V=falha e F=sucesso. "
            f"Obtido V={vulnerable.exit_code}, F={fixed.exit_code}"
        )
    print("  OK  Oráculo sintético: V falha; F passa")


def cmd_make_toy(args: argparse.Namespace, paths: ProjectPaths) -> int:
    try:
        commits = create_toy_upstream(paths, force=args.force)
        print("Caso sintético criado.")
    except FileExistsError:
        commits = read_toy_commits(paths)
        print("Caso sintético já existia; commits reaproveitados.")
    print(f"  V: {commits['vulnerable']}")
    print(f"  F: {commits['fixed']}")
    if args.build_images:
        print("Construindo imagens Docker (pode demorar no primeiro uso)...")
        build_toy_images(paths, commits)
        _verify_toy(paths)
    else:
        print("Imagens ainda não construídas. Rode novamente com --build-images.")
    return 0


def cmd_plan(args: argparse.Namespace, paths: ProjectPaths) -> int:
    experiment = load_experiment(paths)
    cases = load_public_cases(paths)
    models = load_models(paths)
    case = select(cases, args.case, "Caso")
    model = select(models, args.model, "Modelo")
    codes = [args.condition] if args.condition else ["A", "B", "C", "D"]
    raw = json.loads(paths.experiment_config.read_text(encoding="utf-8"))
    max_tokens = raw.get("token_stop_threshold", raw.get("max_total_tokens_per_job"))
    baseline = raw.get("baseline_tag", "")
    print(f"Plano: caso={case.id}, modelo={model.label}, repetição={args.repetition}")
    print(f"ID do modelo: {model.model_id}")
    if baseline:
        print(f"Baseline: {baseline}")
    if max_tokens is not None:
        metric = raw.get("token_stop_metric", "input_plus_output")
        print(
            f"token_stop_threshold: {max_tokens} "
            f"(metric={metric}; stream usage + cancel; may overshoot one turn)"
        )
    print(f"Teto bruto por job: US$ {experiment.max_raw_cost_usd_per_job:.2f}")
    print(f"Fases máximas: {experiment.max_phases_per_job}")
    if not model.configured:
        print("AVISO: substitua o ID pelo valor retornado por doctor --online.")
    for code in codes:
        condition = select(experiment.conditions, code, "Condição")
        print(
            f"  {code}: orchestration={condition.orchestration}; "
            f"context={condition.context}; "
            f"4 chamadas; teto bruto US$ {experiment.max_raw_cost_usd_per_job:.2f}"
        )
    print("Nenhuma chamada de IA foi feita.")
    return 0


def _observed_raw_cost(paths: ProjectPaths, results_dir: str) -> float:
    total = 0.0
    root = paths.root / results_dir
    if not root.exists():
        return total
    for record_path in root.glob("*/record.json"):
        try:
            record = json.loads(record_path.read_text(encoding="utf-8"))
            cost = record.get("total_cost") or {}
            if not cost.get("settled"):
                continue
            raw = cost.get("raw_cost_usd")
            if raw is None:
                continue
            total += float(raw)
        except (OSError, ValueError, TypeError):
            continue
    return total


def cmd_run(args: argparse.Namespace, paths: ProjectPaths) -> int:
    if not args.confirm_spend:
        print("Execução recusada: use --confirm-spend após revisar `tcc-pilot plan`.", file=sys.stderr)
        return 2
    if not os.environ.get("CURSOR_API_KEY"):
        print("CURSOR_API_KEY não está definida; a chave nunca deve ir no repositório.", file=sys.stderr)
        return 2
    experiment = load_experiment(paths)
    case = select(load_public_cases(paths), args.case, "Caso")
    oracle = select(load_oracles(paths), args.case, "Oráculo")
    model = select(load_models(paths), args.model, "Modelo")
    condition = select(experiment.conditions, args.condition, "Condição")
    if not case.enabled:
        raise ConfigurationError(f"Caso desabilitado: {case.id}")
    if not model.enabled:
        raise ConfigurationError(f"Modelo desabilitado em config/models.json: {model.label}")
    if not model.configured:
        raise ConfigurationError("ID do modelo ainda é placeholder; rode doctor --online")
    runner = DockerRunner(experiment.docker)
    for image in (case.vulnerable_image, case.fixed_image):
        if not runner.image_exists(image):
            raise ConfigurationError(f"Imagem Docker ausente: {image}")
    observed = _observed_raw_cost(paths, experiment.results_dir)
    if observed >= experiment.pilot_raw_cost_cap_usd:
        raise ConfigurationError(
            f"Teto global bruto atingido: US$ {observed:.2f} / {experiment.pilot_raw_cost_cap_usd:.2f}"
        )
    result_dir = run_job(paths, case, oracle, condition, model, args.repetition)
    print(f"Job encerrado: {result_dir.relative_to(paths.root)}")
    print("Execute agora: tcc-pilot evaluate --latest")
    return 0


def _latest_result(paths: ProjectPaths, results_dir: str) -> Path:
    root = paths.root / results_dir
    candidates = [path for path in root.iterdir() if path.is_dir() and (path / "record.json").is_file()]
    if not candidates:
        raise ConfigurationError("Nenhum resultado encontrado")
    return max(candidates, key=lambda item: item.stat().st_mtime)


def cmd_evaluate(args: argparse.Namespace, paths: ProjectPaths) -> int:
    experiment = load_experiment(paths)
    result_dir = _latest_result(paths, experiment.results_dir) if args.latest else Path(args.result)
    if not result_dir.is_absolute():
        result_dir = paths.root / result_dir
    record = json.loads((result_dir / "record.json").read_text(encoding="utf-8"))
    case = select(load_public_cases(paths), str(record["case_id"]), "Caso")
    evaluation = evaluate_result(result_dir, case, experiment)
    print(f"Resultado: {'SUCESSO' if evaluation.get('success') else 'NÃO VALIDADO'}")
    print(f"Categoria: {evaluation.get('failure_category')}")
    print(f"Registro: {(result_dir / 'record.json').relative_to(paths.root)}")
    return 0 if evaluation.get("success") else 1


def cmd_tool_probe(args: argparse.Namespace, paths: ProjectPaths) -> int:
    if not args.confirm_spend:
        print(
            "Preflight recusado: use --confirm-spend após revisar o plano. "
            "tool-probe é infraestrutura, nunca experimento.",
            file=sys.stderr,
        )
        return 2
    if not os.environ.get("CURSOR_API_KEY"):
        print("CURSOR_API_KEY não está definida; a chave nunca deve ir no repositório.", file=sys.stderr)
        return 2
    model = select(load_models(paths), args.model, "Modelo")
    if not model.enabled:
        raise ConfigurationError(f"Modelo desabilitado em config/models.json: {model.label}")
    if not model.configured:
        raise ConfigurationError("ID do modelo ainda é placeholder; rode doctor --online")
    print("Iniciando tool-probe (infrastructure preflight; não é experimento A–D).")
    result = run_tool_probe(paths, model)
    print(f"success={result.success}")
    print(f"classification={result.classification}")
    print(f"record={result.record_path}")
    if result.cost.settled:
        print(f"raw_cost_usd={result.cost.raw_cost_usd}")
        print(f"charged_usd={result.cost.charged_usd}")
    else:
        print("cost=unsettled (null); confira o painel do Cursor")
    if result.error:
        print(f"error={result.error}", file=sys.stderr)
    return 0 if result.success else 1


def cmd_batch_plan(args: argparse.Namespace, paths: ProjectPaths) -> int:
    from .batch_supervisor import load_case_queue, remaining_queue

    experiment = load_experiment(paths)
    raw = json.loads(paths.experiment_config.read_text(encoding="utf-8"))
    freeze = paths.root / str(raw.get("sample_freeze", "config/sample_freeze_v1.4.json"))
    queue = remaining_queue(
        load_case_queue(freeze, args.case),
        from_condition=args.from_condition,
    )
    print(f"Batch plan: case={args.case} baseline={raw.get('baseline_tag')}")
    print(f"Freeze: {freeze.relative_to(paths.root)}")
    print(f"token_stop: {raw.get('token_stop_threshold')} metric={raw.get('token_stop_metric')}")
    print("Queue (sequential, no auto-retry):")
    for unit in queue:
        print(f"  - {unit.case_id} / {unit.condition} / {unit.model} / rep {unit.repetition}")
    print("Nenhuma chamada de IA foi feita.")
    return 0


def cmd_batch_run(args: argparse.Namespace, paths: ProjectPaths) -> int:
    from .batch_supervisor import run_case_batch

    if not args.confirm_spend:
        print("Batch recusado: use --confirm-spend após revisar `tcc-pilot batch-plan`.", file=sys.stderr)
        return 2
    reports = run_case_batch(
        paths,
        case_id=args.case,
        from_condition=args.from_condition,
        confirm_spend=True,
        skip_completed=not args.force_rerun,
    )
    for report in reports:
        gate = report.gate
        skip = " skipped" if report.skipped_already_completed else ""
        print(
            f"{report.unit.condition}: run_id={report.run_id} "
            f"service={report.service_total_tokens} "
            f"outcome={gate.model_outcome if gate else None} "
            f"advance={report.advanced} "
            f"stop={gate.stop_reason if gate and not gate.advance else None}"
            f"{skip}"
        )
    if not reports:
        return 1
    last = reports[-1]
    if last.gate and last.gate.advance and len(reports) > 0:
        raw = json.loads(paths.experiment_config.read_text(encoding="utf-8"))
        from .batch_supervisor import load_case_queue, remaining_queue

        freeze = paths.root / str(raw.get("sample_freeze", "config/sample_freeze_v1.4.json"))
        intended = remaining_queue(load_case_queue(freeze, args.case), from_condition=args.from_condition)
        if len(reports) == len(intended) and all(r.advanced for r in reports):
            print(
                f"Batch complete for {args.case} (stop_reason=case_completed). "
                "Do not start the next case."
            )
            return 0
    if last.gate and not last.gate.advance:
        print(f"Batch stopped at {last.unit.condition}: {last.gate.stop_reason}", file=sys.stderr)
        return 1
    print(f"Batch finished with {len(reports)} job(s).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tcc-pilot", description="Controlador do piloto acadêmico")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="Verifica ambiente, sem executar agentes")
    doctor.add_argument("--online", action="store_true", help="Autentica e consulta o catálogo")
    doctor.add_argument("--catalog-out", default="artifacts/model_catalog.json")

    toy = sub.add_parser("make-toy-case", help="Cria caso sintético V/F")
    toy.add_argument("--build-images", action="store_true")
    toy.add_argument("--force", action="store_true")

    plan = sub.add_parser("plan", help="Mostra o job sem gastar créditos")
    plan.add_argument("--case", required=True)
    plan.add_argument("--model", required=True)
    plan.add_argument("--condition", choices=["A", "B", "C", "D"])
    plan.add_argument("--repetition", type=int, default=1)

    run = sub.add_parser("run", help="Executa um único job com o Cursor SDK")
    run.add_argument("--case", required=True)
    run.add_argument("--condition", required=True, choices=["A", "B", "C", "D"])
    run.add_argument("--model", required=True)
    run.add_argument("--repetition", type=int, default=1)
    run.add_argument("--confirm-spend", action="store_true")

    evaluate = sub.add_parser("evaluate", help="Executa o teste gerado em V e F")
    target = evaluate.add_mutually_exclusive_group(required=True)
    target.add_argument("--latest", action="store_true")
    target.add_argument("--result")

    probe = sub.add_parser(
        "tool-probe",
        help="Preflight pago: verifica se custom tools são invocáveis (não é experimento)",
    )
    probe.add_argument("--model", required=True)
    probe.add_argument("--confirm-spend", action="store_true")

    batch_plan = sub.add_parser("batch-plan", help="Mostra fila congelada do caso (sem IA)")
    batch_plan.add_argument("--case", required=True)
    batch_plan.add_argument("--from-condition", choices=["A", "B", "C", "D"])

    batch_run = sub.add_parser(
        "batch-run",
        help="Executa fila do caso sequencialmente com gates; nunca repete automaticamente",
    )
    batch_run.add_argument("--case", required=True)
    batch_run.add_argument("--from-condition", choices=["A", "B", "C", "D"])
    batch_run.add_argument("--confirm-spend", action="store_true")
    batch_run.add_argument(
        "--force-rerun",
        action="store_true",
        help="Ignora proteção: reexecuta unidades já concluídas (gasto novo)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        paths = ProjectPaths(project_root())
        if args.command == "doctor":
            return cmd_doctor(args, paths)
        if args.command == "make-toy-case":
            return cmd_make_toy(args, paths)
        if args.command == "plan":
            return cmd_plan(args, paths)
        if args.command == "run":
            return cmd_run(args, paths)
        if args.command == "evaluate":
            return cmd_evaluate(args, paths)
        if args.command == "tool-probe":
            return cmd_tool_probe(args, paths)
        if args.command == "batch-plan":
            return cmd_batch_plan(args, paths)
        if args.command == "batch-run":
            return cmd_batch_run(args, paths)
        parser.error("Comando não implementado")
    except (ConfigurationError, FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    return 0

