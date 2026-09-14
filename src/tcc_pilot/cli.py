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


def cmd_main_plan(args: argparse.Namespace, paths: ProjectPaths) -> int:
    from .main_queue import (
        UNITS_PER_CASE,
        dry_run_ids,
        load_main_queue,
        remaining_luna_after_first_case,
        remaining_main_queue,
        sample_is_scientifically_frozen,
    )

    config_path = paths.main_experiment_config
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    freeze = paths.root / str(raw.get("sample_freeze", "config/main_sample_freeze_v1.0.json"))
    freeze_data = json.loads(freeze.read_text(encoding="utf-8"))
    queue = load_main_queue(freeze)
    if args.dry_run:
        ids = dry_run_ids(queue)
        out = paths.root / "artifacts" / "main-batch" / "dry-run-ids.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        write_json(out, {"count": len(ids), "unit_ids": ids})
        print(f"dry-run: {len(ids)} unique unit IDs (30×4×3 Luna + 30×4×3 Terra + 5×4×3 Sol = 780)")
        for unit_id in ids:
            print(unit_id)
        print(f"Salvo em: {out.relative_to(paths.root)}")
        print("Nenhuma chamada de IA foi feita.")
        return 0
    from_index = args.from_index
    segment_flags = sum(
        bool(flag)
        for flag in (
            args.continue_luna_only,
            args.continue_terra_only,
            args.continue_sol_only,
            args.continue_after_first_case,
        )
    )
    if segment_flags > 1:
        print(
            "ERRO: use apenas um de --continue-luna-only, --continue-terra-only, "
            "--continue-sol-only ou --continue-after-first-case",
            file=sys.stderr,
        )
        return 2
    if args.continue_terra_only:
        from .main_queue import LUNA_TERRA_UNIT_COUNT, terra_segment

        remaining = terra_segment(queue)
        from_index = LUNA_TERRA_UNIT_COUNT
    elif args.continue_sol_only:
        from .main_queue import LUNA_TERRA_UNIT_COUNT, SOL_UNIT_COUNT, sol_segment

        remaining = sol_segment(queue)
        from_index = LUNA_TERRA_UNIT_COUNT * 2
        assert len(remaining) == SOL_UNIT_COUNT
    elif args.continue_luna_only:
        remaining = remaining_luna_after_first_case(queue)
        from_index = UNITS_PER_CASE
    elif args.continue_after_first_case and from_index == 0:
        from_index = UNITS_PER_CASE
        remaining = remaining_main_queue(queue, from_index=from_index)
    else:
        remaining = remaining_main_queue(queue, from_index=from_index)
    if (
        not args.continue_after_first_case
        and not args.continue_luna_only
        and not args.continue_terra_only
        and not args.continue_sol_only
        and queue
    ):
        remaining = [
            unit
            for unit in remaining
            if unit.case_id == queue[0].case_id and unit.model == queue[0].model
        ]
    print(f"Main plan: baseline={raw.get('baseline_tag')}")
    print(f"Freeze: {freeze.relative_to(paths.root)}")
    print(f"Results: {raw.get('results_dir')}")
    print(f"token_stop: {raw.get('token_stop_threshold')} metric={raw.get('token_stop_metric')}")
    print(
        f"global_canonical_token_budget: {raw.get('global_canonical_token_budget')} "
        f"(frozen={raw.get('global_canonical_token_budget_frozen', False)})"
    )
    print(
        f"from_index={from_index} continue_after_first_case={args.continue_after_first_case} "
        f"continue_luna_only={args.continue_luna_only} continue_terra_only={args.continue_terra_only} "
        f"continue_sol_only={args.continue_sol_only}"
    )
    print(f"Queue units: {len(remaining)} (full={len(queue)}=780)")
    print("Sequential; no auto-retry; valid model failure does not stop.")
    for unit in remaining[:12]:
        print(f"  - {unit.unit_id}")
    if len(remaining) > 12:
        print(f"  ... +{len(remaining) - 12} unidades")
    print("Nenhuma chamada de IA foi feita.")
    if not sample_is_scientifically_frozen(freeze_data):
        print("AVISO: fila draft — main-run recusa execução até freeze científico GO.")
    return 0


def cmd_main_run(args: argparse.Namespace, paths: ProjectPaths) -> int:
    from .batch_supervisor import run_main_batch

    if args.dry_run:
        reports = run_main_batch(
            paths,
            confirm_spend=False,
            dry_run=True,
            require_frozen=False,
        )
        ids_path = paths.root / "artifacts" / "main-batch" / "dry-run-ids.json"
        payload = json.loads(ids_path.read_text(encoding="utf-8")) if ids_path.is_file() else {}
        print(f"dry-run: {payload.get('count', 0)} unique unit IDs (780)")
        for unit_id in payload.get("unit_ids") or []:
            print(unit_id)
        print("Nenhuma chamada de IA foi feita.")
        return 0 if payload.get("count") == 780 else 1
    if not args.confirm_spend:
        print("Main recusado: use --confirm-spend após revisar `tcc-pilot main-plan`.", file=sys.stderr)
        return 2
    reports = run_main_batch(
        paths,
        confirm_spend=True,
        continue_after_first_case=args.continue_after_first_case,
        continue_luna_only=args.continue_luna_only,
        continue_terra_only=args.continue_terra_only,
        continue_sol_only=args.continue_sol_only,
        from_index=args.from_index,
        skip_completed=not args.force_rerun,
        require_frozen=True,
    )
    for report in reports:
        gate = report.gate
        skip = " skipped" if report.skipped_already_completed else ""
        unit = report.unit
        print(
            f"{unit.case_id}/{unit.condition}/r{unit.repetition}: run_id={report.run_id} "
            f"service={report.service_total_tokens} "
            f"outcome={gate.model_outcome if gate else None} "
            f"advance={report.advanced} "
            f"stop={gate.stop_reason if gate and not gate.advance else None}"
            f"{skip}"
        )
    if not reports:
        return 1
    last = reports[-1]
    if last.gate and not last.gate.advance:
        print(
            f"Main stopped at {last.unit.case_id}/{last.unit.condition}/r{last.unit.repetition}: "
            f"{last.gate.stop_reason}",
            file=sys.stderr,
        )
        return 1
    reason = None
    summary_path = paths.root / "artifacts" / "main-batch" / "batch-summary.json"
    if summary_path.is_file():
        reason = json.loads(summary_path.read_text(encoding="utf-8")).get("stop_reason")
    print(f"Main finished with {len(reports)} job(s). stop_reason={reason}")
    if reason == "first_case_checkpoint":
        print("STOP humano: capturar painel e só então --continue-luna-only (348 Luna) ou --continue-after-first-case (768).")
    elif reason == "luna_segment_completed":
        print("Segmento Luna completo (360/360). Próximo bloco explícito: Terra (360 jobs).")
    elif reason == "terra_segment_completed":
        print("Segmento Terra completo (360/360). Próximo bloco explícito: Sol (60 jobs) após GO.")
    elif reason == "sol_segment_completed":
        print("Segmento Sol original completo (60/60). Checkpoint de cota; depois sol-extension-run --block ext1.")
    return 0


def cmd_sol_extension_plan(args: argparse.Namespace, paths: ProjectPaths) -> int:
    from .sol_extension import (
        BLOCK_JOBS,
        expand_sol_units_for_cases,
        extension_block_case_ids,
        load_sol_extension_config,
        quota_allows_next_block,
        select_extension_case_ids,
    )

    freeze = paths.root / "config" / "main_sample_freeze_v1.0.json"
    ext_path = paths.root / "config" / "sol_extension_v1.0.json"
    freeze_data = json.loads(freeze.read_text(encoding="utf-8"))
    ext_config = load_sol_extension_config(ext_path)
    selected = select_extension_case_ids(freeze_data)
    case_ids = extension_block_case_ids(selected, args.block)
    all_ids = [str(item["id"]) for item in freeze_data["cases"]]
    units = expand_sol_units_for_cases(case_ids, all_case_ids_in_order=all_ids)
    print(f"Sol extension plan: block={args.block} amendment={ext_config.get('amendment_id')}")
    print(f"Parent baseline: {ext_config.get('parent_baseline_tag')} @ {ext_config.get('parent_baseline_commit')}")
    print(f"Cases ({len(case_ids)}): {', '.join(case_ids)}")
    print(f"Jobs: {len(units)} (expected {BLOCK_JOBS})")
    print(f"Cohort: extension · results_dir={ext_config.get('results_dir')}")
    print(f"Global cap shared: {ext_config.get('global_canonical_token_budget')}")
    if args.uso_atual_pct is not None and args.consumo_pct_bloco_anterior is not None:
        ok = quota_allows_next_block(
            uso_atual_pct=args.uso_atual_pct,
            consumo_pct_bloco_anterior=args.consumo_pct_bloco_anterior,
        )
        projected = args.uso_atual_pct + 1.10 * args.consumo_pct_bloco_anterior
        print(f"Quota gate: {args.uso_atual_pct} + 1.10*{args.consumo_pct_bloco_anterior} = {projected:.2f} <= 85 → {ok}")
    for unit in units[:12]:
        print(f"  - {unit.unit_id}")
    if len(units) > 12:
        print(f"  ... +{len(units) - 12} unidades")
    print("HOLD: nenhuma chamada de IA. Sol só após tag + GO explícito.")
    return 0 if len(units) == BLOCK_JOBS else 1


def cmd_sol_extension_run(args: argparse.Namespace, paths: ProjectPaths) -> int:
    from .batch_supervisor import run_sol_extension_batch

    if not args.confirm_spend:
        print("Sol extension recusado: use --confirm-spend após sol-extension-plan.", file=sys.stderr)
        return 2
    reports = run_sol_extension_batch(
        paths,
        block=args.block,
        confirm_spend=True,
        skip_completed=not args.force_rerun,
        uso_atual_pct=args.uso_atual_pct,
        consumo_pct_bloco_anterior=args.consumo_pct_bloco_anterior,
    )
    for report in reports:
        gate = report.gate
        unit = report.unit
        skip = " skipped" if report.skipped_already_completed else ""
        print(
            f"{unit.unit_id}: service={report.service_total_tokens} "
            f"advance={report.advanced}{skip}"
        )
    summary = paths.root / "artifacts" / "sol-extension" / "batch-summary.json"
    reason = None
    if summary.is_file():
        reason = json.loads(summary.read_text(encoding="utf-8")).get("stop_reason")
    print(f"Sol extension finished with {len(reports)} job(s). stop_reason={reason}")
    if not reports:
        return 1
    if reports[-1].gate and not reports[-1].gate.advance:
        return 1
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

    main_plan = sub.add_parser(
        "main-plan",
        help="Mostra a fila draft/congelada de 780 unidades (sem IA)",
    )
    main_plan.add_argument("--from-index", type=int, default=0)
    main_plan.add_argument(
        "--continue-after-first-case",
        action="store_true",
        help="Planeja os 768 jobs restantes (Luna+Terra+Sol) após checkpoint do primeiro caso",
    )
    main_plan.add_argument(
        "--continue-luna-only",
        action="store_true",
        help="Planeja os 348 jobs Luna restantes (casos 02–30) após checkpoint do caso 01",
    )
    main_plan.add_argument(
        "--continue-terra-only",
        action="store_true",
        help="Planeja os 360 jobs Terra após o segmento Luna completo",
    )
    main_plan.add_argument(
        "--continue-sol-only",
        action="store_true",
        help="Planeja os 60 jobs Sol da fila congelada após Luna+Terra",
    )
    main_plan.add_argument(
        "--dry-run",
        action="store_true",
        help="Emite 780 IDs únicos sem Luna/Terra/Sol",
    )

    main_run = sub.add_parser(
        "main-run",
        help="Executa a fase principal: checkpoint Luna, Luna, Terra, Sol, ou fila completa",
    )
    main_run.add_argument("--confirm-spend", action="store_true")
    main_run.add_argument("--from-index", type=int, default=0)
    main_run.add_argument(
        "--continue-after-first-case",
        action="store_true",
        help="Após GO humano do 1º caso, segue 768 jobs (Luna+Terra+Sol) sem aprovação entre casos",
    )
    main_run.add_argument(
        "--continue-luna-only",
        action="store_true",
        help="Após GO humano do 1º caso, segue só os 348 jobs Luna dos casos 02–30",
    )
    main_run.add_argument(
        "--continue-terra-only",
        action="store_true",
        help="Após Luna completo, segue os 360 jobs Terra (sem Sol)",
    )
    main_run.add_argument(
        "--continue-sol-only",
        action="store_true",
        help="Após Luna+Terra, segue os 60 jobs Sol da fila congelada (cohort=original)",
    )
    main_run.add_argument(
        "--force-rerun",
        action="store_true",
        help="Ignora proteção: reexecuta unidades já concluídas (gasto novo)",
    )
    main_run.add_argument(
        "--dry-run",
        action="store_true",
        help="Emite 780 IDs únicos sem gastar modelos e sem exigir freeze científico",
    )

    sol_ext_plan = sub.add_parser(
        "sol-extension-plan",
        help="Mostra bloco Ext1/Ext2 da emenda Sol (sem IA; HOLD até tag+GO)",
    )
    sol_ext_plan.add_argument("--block", required=True, choices=["ext1", "ext2"])
    sol_ext_plan.add_argument("--uso-atual-pct", type=float, default=None)
    sol_ext_plan.add_argument("--consumo-pct-bloco-anterior", type=float, default=None)

    sol_ext_run = sub.add_parser(
        "sol-extension-run",
        help="Executa Ext1/Ext2 (cohort=extension); compartilham teto 780M",
    )
    sol_ext_run.add_argument("--block", required=True, choices=["ext1", "ext2"])
    sol_ext_run.add_argument("--confirm-spend", action="store_true")
    sol_ext_run.add_argument("--force-rerun", action="store_true")
    sol_ext_run.add_argument("--uso-atual-pct", type=float, default=None)
    sol_ext_run.add_argument("--consumo-pct-bloco-anterior", type=float, default=None)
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
        if args.command == "main-plan":
            return cmd_main_plan(args, paths)
        if args.command == "main-run":
            return cmd_main_run(args, paths)
        if args.command == "sol-extension-plan":
            return cmd_sol_extension_plan(args, paths)
        if args.command == "sol-extension-run":
            return cmd_sol_extension_run(args, paths)
        parser.error("Comando não implementado")
    except (ConfigurationError, FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    return 0

