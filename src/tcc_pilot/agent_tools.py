from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .docker_runner import DockerRunner
from .domain import Condition, PublicCase
from .util import run_checked


class ToolPolicyError(ValueError):
    pass


class ControlledTools:
    def __init__(
        self,
        workspace: Path,
        case: PublicCase,
        condition: Condition,
        docker: DockerRunner,
    ):
        self.workspace = workspace.resolve()
        self.tests_dir = (self.workspace / case.generated_tests_dir).resolve()
        self.case = case
        self.condition = condition
        self.docker = docker
        self.write_enabled = False
        self.tests_dir.mkdir(parents=True, exist_ok=True)

    def enable_writes(self) -> None:
        self.write_enabled = True

    def _test_path(self, relative_path: str) -> Path:
        if not relative_path or Path(relative_path).is_absolute():
            raise ToolPolicyError("Use um caminho relativo dentro da pasta de testes")
        candidate = (self.tests_dir / relative_path).resolve()
        if candidate == self.tests_dir or self.tests_dir not in candidate.parents:
            raise ToolPolicyError("Tentativa de escrita fora da pasta de testes")
        if candidate.suffix != ".py":
            raise ToolPolicyError("Somente arquivos .py são aceitos")
        return candidate

    def write_test_file(self, args: dict[str, Any], _context: Any = None) -> dict[str, Any]:
        if not self.write_enabled:
            raise ToolPolicyError("A escrita só é liberada na fase final")
        relative_path = str(args.get("path", ""))
        content = str(args.get("content", ""))
        if len(content.encode("utf-8")) > 100_000:
            raise ToolPolicyError("Arquivo de teste excede 100 KB")
        target = self._test_path(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {"ok": True, "path": target.relative_to(self.workspace).as_posix(), "bytes": len(content)}

    def run_candidate_tests(self, _args: dict[str, Any], _context: Any = None) -> dict[str, Any]:
        if not self.write_enabled:
            raise ToolPolicyError("A execução de candidatos só é liberada na fase final")
        result = self.docker.run_tests(self.case, self.tests_dir, self.case.vulnerable_image)
        return {
            "exit_code": result.exit_code,
            "passed": result.passed,
            "timed_out": result.timed_out,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "interpretation": (
                "Vulnerabilidade demonstrada somente se a falha for uma asserção comportamental intencional."
                if not result.passed
                else "O teste passou em V e ainda não distingue a vulnerabilidade."
            ),
        }

    def git_history(self, args: dict[str, Any], _context: Any = None) -> dict[str, Any]:
        if self.condition.context != "history":
            raise ToolPolicyError("Histórico Git não está disponível nesta condição")
        operation = str(args.get("operation", "log"))
        if operation == "log":
            limit = max(1, min(int(args.get("limit", 30)), 100))
            command = [
                "git",
                "log",
                f"--max-count={limit}",
                "--date=iso-strict",
                "--pretty=format:%H%x09%ad%x09%s",
            ]
            path = args.get("path")
            if path:
                command.extend(["--", self._safe_repo_path(str(path))])
        elif operation == "show":
            commit = self._reachable_commit(str(args.get("commit", "HEAD")))
            command = ["git", "show", "--stat", "--patch", "--no-ext-diff", commit]
            path = args.get("path")
            if path:
                command.extend(["--", self._safe_repo_path(str(path))])
        elif operation == "blame":
            path = self._safe_repo_path(str(args.get("path", "")))
            command = ["git", "blame", "--date=iso-strict", "--", path]
        else:
            raise ToolPolicyError("Operações aceitas: log, show, blame")
        result = run_checked(command, cwd=self.workspace, timeout=30)
        return {"operation": operation, "output": result.stdout[-30000:]}

    def _safe_repo_path(self, value: str) -> str:
        if not value or Path(value).is_absolute() or ".." in Path(value).parts:
            raise ToolPolicyError("Caminho Git inválido")
        resolved = (self.workspace / value).resolve()
        if self.workspace not in resolved.parents and resolved != self.workspace:
            raise ToolPolicyError("Caminho fora do workspace")
        return Path(value).as_posix()

    def _reachable_commit(self, value: str) -> str:
        if not re.fullmatch(r"(?:HEAD|[0-9a-fA-F]{7,40})", value):
            raise ToolPolicyError("Commit inválido")
        commit = run_checked(["git", "rev-parse", "--verify", f"{value}^{{commit}}"], cwd=self.workspace).stdout.strip()
        check = run_checked(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=self.workspace)
        del check
        return commit

    def as_cursor_custom_tools(self) -> dict[str, Any]:
        try:
            from cursor_sdk import CustomTool
        except ImportError as exc:
            raise RuntimeError("cursor-sdk não está instalado") from exc
        tools: dict[str, Any] = {
            "write_test_file": CustomTool(
                description="Grava um arquivo Python somente em .tcc_generated_tests/.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Caminho relativo, como test_regression.py"},
                        "content": {"type": "string", "description": "Conteúdo Python completo"},
                    },
                    "required": ["path", "content"],
                },
                execute=self.write_test_file,
            ),
            "run_candidate_tests": CustomTool(
                description="Executa os testes gerados no container vulnerável isolado e sem rede.",
                input_schema={"type": "object", "properties": {}},
                execute=self.run_candidate_tests,
            ),
        }
        if self.condition.context == "history":
            tools["git_history"] = CustomTool(
                description="Consulta somente o histórico Git alcançável até a revisão atual.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "operation": {"type": "string", "enum": ["log", "show", "blame"]},
                        "commit": {"type": "string"},
                        "path": {"type": "string"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                    },
                    "required": ["operation"],
                },
                execute=self.git_history,
            )
        return tools
