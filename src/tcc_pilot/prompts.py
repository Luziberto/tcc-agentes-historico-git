from __future__ import annotations

from pathlib import Path

from .domain import Condition, ProjectPaths, PublicCase
from .util import sha256_text


SINGLE_PHASES = (
    ("explorer", "single/phase_1.md"),
    ("security_analyst", "single/phase_2.md"),
    ("test_designer", "single/phase_3.md"),
    ("implementer", "single/phase_4.md"),
)

MULTI_PHASES = (
    ("architecture_analyst", "multi/architecture.md"),
    ("security_analyst", "multi/security.md"),
    ("test_designer", "multi/designer.md"),
    ("coordinator", "multi/coordinator.md"),
)


def read_prompt(paths: ProjectPaths, relative: str) -> str:
    return (paths.prompts / relative).read_text(encoding="utf-8")


def base_prompt(
    paths: ProjectPaths,
    case: PublicCase,
    condition: Condition,
    word_limit: int,
) -> str:
    context_description = (
        "current snapshot without Git metadata"
        if condition.context == "snapshot"
        else "current snapshot and Git history reachable only through this revision"
    )
    return read_prompt(paths, "common.md").format(
        word_limit=word_limit,
        case_id=case.id,
        task=case.task,
        context_description=context_description,
    )


def prompt_bundle_hash(paths: ProjectPaths) -> str:
    content: list[str] = []
    for path in sorted(paths.prompts.rglob("*.md")):
        content.append(path.relative_to(paths.prompts).as_posix())
        content.append(path.read_text(encoding="utf-8"))
    return sha256_text("\n".join(content))

