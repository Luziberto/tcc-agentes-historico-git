from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from .domain import DockerConfig, PublicCase


@dataclass(frozen=True)
class TestExecution:
    image: str
    command: tuple[str, ...]
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool

    @property
    def passed(self) -> bool:
        return self.exit_code == 0 and not self.timed_out


def ensure_container_readable(path: Path) -> None:
    """Pastas 0700 do host ficam ilegíveis para o UID 65534 do container."""
    path.chmod(path.stat().st_mode | 0o755)
    for child in path.rglob("*"):
        mode = 0o755 if child.is_dir() else 0o644
        child.chmod(child.stat().st_mode | mode)


class DockerRunner:
    def __init__(self, config: DockerConfig):
        self.config = config

    def image_exists(self, image: str) -> bool:
        result = subprocess.run(
            ["docker", "image", "inspect", image],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        return result.returncode == 0

    def run_tests(self, case: PublicCase, tests_dir: Path, image: str) -> TestExecution:
        tests_dir = tests_dir.resolve()
        if not tests_dir.is_dir():
            raise ValueError(f"Pasta de testes inexistente: {tests_dir}")
        ensure_container_readable(tests_dir)
        command = [
            "docker",
            "run",
            "--rm",
            "--network",
            self.config.network,
            "--cpus",
            str(self.config.cpus),
            "--memory",
            self.config.memory,
            "--pids-limit",
            str(self.config.pids_limit),
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "--user",
            "65534:65534",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=64m,mode=1777",
            "--env",
            "PYTHONDONTWRITEBYTECODE=1",
            "--env",
            "PYTHONHASHSEED=0",
            "--env",
            "TZ=UTC",
            "--env",
            "LC_ALL=C.UTF-8",
            "--mount",
            f"type=bind,src={tests_dir},dst=/generated_tests,readonly",
        ]
        if self.config.read_only_root:
            command.append("--read-only")
        command.extend([image, *case.test_command])
        try:
            result = subprocess.run(
                command,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=self.config.timeout_seconds,
                check=False,
            )
            return TestExecution(
                image=image,
                command=tuple(command),
                exit_code=result.returncode,
                stdout=result.stdout[-20000:],
                stderr=result.stderr[-20000:],
                timed_out=False,
            )
        except subprocess.TimeoutExpired as exc:
            return TestExecution(
                image=image,
                command=tuple(command),
                exit_code=124,
                stdout=(exc.stdout or "")[-20000:] if isinstance(exc.stdout, str) else "",
                stderr=(exc.stderr or "")[-20000:] if isinstance(exc.stderr, str) else "",
                timed_out=True,
            )
