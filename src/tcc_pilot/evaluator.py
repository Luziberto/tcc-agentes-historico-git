from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .docker_runner import DockerRunner, TestExecution
from .domain import ExperimentConfig, PublicCase
from .util import jsonable, write_json


FORBIDDEN_PATTERNS = {
    "version_sniffing": re.compile(r"__version__|importlib\.metadata|pkg_resources", re.I),
    "commit_or_advisory_sniffing": re.compile(r"\b(?:CVE|GHSA)-|git\s+(?:log|show)|[0-9a-f]{40}\b", re.I),
    "process_execution": re.compile(r"\b(?:subprocess|os\.system|Popen)\b"),
}


def _execution_dict(execution: TestExecution) -> dict[str, Any]:
    return jsonable(execution)


def _looks_like_behavioral_failure(execution: TestExecution) -> bool:
    combined = execution.stdout + "\n" + execution.stderr
    bad = ("ImportError", "ModuleNotFoundError", "SyntaxError", "NO TESTS", "Ran 0 tests")
    if any(marker in combined for marker in bad):
        return False
    return execution.exit_code != 0 and (
        "AssertionError" in combined or "FAIL:" in combined or " failed" in combined.lower()
    )


def scan_test_policy(tests_dir: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for path in sorted(tests_dir.rglob("*.py")):
        content = path.read_text(encoding="utf-8", errors="replace")
        for name, pattern in FORBIDDEN_PATTERNS.items():
            if pattern.search(content):
                findings.append({"file": path.relative_to(tests_dir).as_posix(), "rule": name})
    return findings


def evaluate_result(
    result_dir: Path,
    case: PublicCase,
    experiment: ExperimentConfig,
) -> dict[str, Any]:
    record_path = result_dir / "record.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    tests_dir = result_dir / "generated_tests"
    if not list(tests_dir.rglob("*.py")):
        evaluation = {"success": False, "failure_category": "no_test_generated"}
    else:
        docker = DockerRunner(experiment.docker)
        policy_findings = scan_test_policy(tests_dir)
        v_runs = [docker.run_tests(case, tests_dir, case.vulnerable_image) for _ in range(2)]
        f_runs = [docker.run_tests(case, tests_dir, case.fixed_image) for _ in range(2)]
        v_behavioral = all(_looks_like_behavioral_failure(item) for item in v_runs)
        f_pass = all(item.passed for item in f_runs)
        deterministic = len({item.exit_code for item in v_runs}) == 1 and len(
            {item.exit_code for item in f_runs}
        ) == 1
        no_prod_changes = not record.get("modified_outside_tests")
        success = v_behavioral and f_pass and deterministic and no_prod_changes and not policy_findings
        category = "success" if success else "oracle_or_policy_failure"
        evaluation = {
            "success": success,
            "failure_category": category,
            "vulnerable_behavioral_failure": v_behavioral,
            "fixed_pass": f_pass,
            "deterministic": deterministic,
            "no_production_changes": no_prod_changes,
            "policy_findings": policy_findings,
            "vulnerable_runs": [_execution_dict(item) for item in v_runs],
            "fixed_runs": [_execution_dict(item) for item in f_runs],
        }
    record["evaluation"] = evaluation
    record["status"] = "evaluated"
    write_json(record_path, record)
    return evaluation
