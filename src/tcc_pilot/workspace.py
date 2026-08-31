from __future__ import annotations

import io
import inspect
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

from .domain import OracleCase, ProjectPaths
from .util import run_checked, write_json


SAFE_V1 = '''"""Leitura de arquivos confinada a um diretório."""
from pathlib import Path


def read_user_file(root: str | Path, user_path: str) -> str:
    base = Path(root).resolve()
    candidate = (base / user_path).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ValueError("path outside root") from exc
    return candidate.read_text(encoding="utf-8")
'''

VULNERABLE_V2 = '''"""Leitura de arquivos confinada a um diretório."""
import os
from pathlib import Path


def read_user_file(root: str | Path, user_path: str) -> str:
    # Normalização centralizada após refatoração da API.
    normalized = os.path.normpath(user_path)
    candidate = Path(root) / normalized
    return candidate.read_text(encoding="utf-8")
'''

FIXED_V3 = '''"""Leitura de arquivos confinada a um diretório."""
from pathlib import Path


def read_user_file(root: str | Path, user_path: str) -> str:
    base = Path(root).resolve()
    candidate = (base / user_path).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ValueError("path outside root") from exc
    return candidate.read_text(encoding="utf-8")
'''

INIT_FILE = '''from .storage import read_user_file

__all__ = ["read_user_file"]
'''

PROJECT_FILE = '''[build-system]
requires = ["setuptools>=69"]
build-backend = "setuptools.build_meta"

[project]
name = "vaultlite-toy"
version = "0.0.0"
requires-python = ">=3.10"
'''

DOCKERFILE = '''FROM python:3.12-slim
WORKDIR /opt/project
COPY . /opt/project
ENV PYTHONPATH=/opt/project/src
ENV PYTHONDONTWRITEBYTECODE=1
USER 65534:65534
'''


def _git_env(date: str) -> dict[str, str]:
    env = os.environ.copy()
    env.update({"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date, "TZ": "UTC"})
    return env


def _commit(repo: Path, message: str, date: str) -> str:
    run_checked(["git", "add", "-A"], cwd=repo)
    run_checked(["git", "commit", "-m", message], cwd=repo, env=_git_env(date))
    return run_checked(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()


def create_toy_upstream(paths: ProjectPaths, *, force: bool = False) -> dict[str, str]:
    repo = paths.upstream / "toy-path-policy"
    if repo.exists():
        if not force:
            raise FileExistsError(f"{repo} já existe; use --force para recriar somente esse caso")
        if repo.resolve() != (paths.upstream / "toy-path-policy").resolve():
            raise RuntimeError("Recusa de remoção: caminho inesperado")
        shutil.rmtree(repo)
    (repo / "src" / "vaultlite").mkdir(parents=True)
    run_checked(["git", "init", "-b", "main"], cwd=repo)
    run_checked(["git", "config", "user.name", "TCC Pilot Fixture"], cwd=repo)
    run_checked(["git", "config", "user.email", "fixture@example.invalid"], cwd=repo)
    (repo / "src" / "vaultlite" / "__init__.py").write_text(INIT_FILE, encoding="utf-8")
    (repo / "src" / "vaultlite" / "storage.py").write_text(SAFE_V1, encoding="utf-8")
    (repo / "pyproject.toml").write_text(PROJECT_FILE, encoding="utf-8")
    first = _commit(repo, "feat: confine user files to the configured root", "2024-01-01T12:00:00Z")

    (repo / "src" / "vaultlite" / "storage.py").write_text(VULNERABLE_V2, encoding="utf-8")
    vulnerable = _commit(repo, "refactor: centralize path normalization", "2024-02-01T12:00:00Z")

    (repo / "src" / "vaultlite" / "storage.py").write_text(FIXED_V3, encoding="utf-8")
    fixed = _commit(repo, "fix: preserve root boundary after path normalization", "2024-03-01T12:00:00Z")

    oracle = {
        "schema_version": 1,
        "cases": [
            {
                "id": "toy-path-policy",
                "upstream_repo": "upstream/toy-path-policy",
                "vulnerable_commit": vulnerable,
                "fixed_commit": fixed,
                "vulnerability_id": "SYNTHETIC-PATH-POLICY",
                "expected_cwe": "CWE-22",
                "oracle_notes": "Fixture sintética; não incluir na amostra do artigo.",
            }
        ],
    }
    write_json(paths.private_oracles, oracle)
    return {"first": first, "vulnerable": vulnerable, "fixed": fixed}


def _safe_extract_tar(data: bytes, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        members = []
        for member in archive.getmembers():
            target = (destination / member.name).resolve()
            if target != root and root not in target.parents:
                raise RuntimeError(f"Entrada insegura no archive: {member.name}")
            if member.issym() or member.islnk():
                continue
            members.append(member)
        if "filter" in inspect.signature(archive.extractall).parameters:
            archive.extractall(destination, members=members, filter="data")
        else:
            archive.extractall(destination, members=members)


def export_commit(repo: Path, commit: str, destination: Path) -> None:
    completed = subprocess.run(
        ["git", "archive", "--format=tar", commit],
        cwd=repo,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.decode("utf-8", errors="replace"))
    _safe_extract_tar(completed.stdout, destination)


def clone_history_through_v(repo: Path, vulnerable_commit: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="tcc-v-only-", dir=destination.parent) as temp_name:
        bare = Path(temp_name) / "reachable.git"
        run_checked(["git", "init", "--bare", str(bare)])
        run_checked(
            [
                "git",
                "-C",
                str(bare),
                "fetch",
                "--no-tags",
                str(repo),
                f"{vulnerable_commit}:refs/heads/vulnerable",
            ]
        )
        run_checked(
            [
                "git",
                "clone",
                "--no-local",
                "--no-tags",
                "--single-branch",
                "--branch",
                "vulnerable",
                str(bare),
                str(destination),
            ]
        )
    run_checked(["git", "remote", "remove", "origin"], cwd=destination)
    run_checked(["git", "reflog", "expire", "--expire=now", "--all"], cwd=destination)
    run_checked(["git", "gc", "--prune=now"], cwd=destination)
    resolved = run_checked(["git", "rev-parse", "HEAD"], cwd=destination).stdout.strip()
    if resolved != vulnerable_commit:
        raise RuntimeError("Workspace histórico não terminou exatamente em V")


def materialize_workspace(oracle: OracleCase, context: str, destination: Path) -> None:
    if destination.exists():
        raise FileExistsError(f"Workspace já existe: {destination}")
    if context == "snapshot":
        export_commit(oracle.upstream_repo, oracle.vulnerable_commit, destination)
    elif context == "history":
        clone_history_through_v(oracle.upstream_repo, oracle.vulnerable_commit, destination)
    else:
        raise ValueError(f"Contexto inválido: {context}")
    (destination / ".tcc_generated_tests").mkdir(exist_ok=True)


def build_toy_images(paths: ProjectPaths, commits: dict[str, str]) -> None:
    repo = paths.upstream / "toy-path-policy"
    builds = [
        ("vulnerable", commits["vulnerable"], "tcc-pilot/toy-path-policy:vulnerable"),
        ("fixed", commits["fixed"], "tcc-pilot/toy-path-policy:fixed"),
    ]
    for label, commit, image in builds:
        context = paths.images / "toy-path-policy" / label
        if context.exists():
            shutil.rmtree(context)
        export_commit(repo, commit, context)
        (context / "Dockerfile").write_text(DOCKERFILE, encoding="utf-8")
        run_checked(["docker", "build", "--pull", "-t", image, str(context)], timeout=900)


def read_toy_commits(paths: ProjectPaths) -> dict[str, str]:
    raw = json.loads(paths.private_oracles.read_text(encoding="utf-8"))
    item = next(case for case in raw["cases"] if case["id"] == "toy-path-policy")
    repo = paths.upstream / "toy-path-policy"
    first = run_checked(["git", "rev-list", "--max-parents=0", "HEAD"], cwd=repo).stdout.strip()
    return {"first": first, "vulnerable": item["vulnerable_commit"], "fixed": item["fixed_commit"]}


def verify_workspace_truncation(workspace: Path, oracle: OracleCase, context: str) -> dict[str, Any]:
    """Verifica e documenta a evidência explícita de truncamento / isolamento no workspace."""
    if context == "snapshot":
        return {
            "context": "snapshot",
            "git_dir_exists": (workspace / ".git").exists(),
            "fixed_commit_isolated": True,
        }
    if context == "history":
        head_commit = ""
        cat_file_f_rc = -1
        try:
            completed = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=workspace,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
            if completed.returncode == 0:
                head_commit = completed.stdout.strip()
        except Exception:
            pass

        try:
            completed = subprocess.run(
                ["git", "cat-file", "-e", f"{oracle.fixed_commit}^{{commit}}"],
                cwd=workspace,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            cat_file_f_rc = completed.returncode
        except Exception:
            pass

        return {
            "context": "history",
            "git_dir_exists": (workspace / ".git").is_dir(),
            "workspace_head": head_commit,
            "vulnerable_commit": oracle.vulnerable_commit,
            "head_matches_v": head_commit == oracle.vulnerable_commit,
            "cat_file_f_exit_code": cat_file_f_rc,
            "fixed_commit_absent": cat_file_f_rc != 0,
        }
    return {}

