"""Global canonical-token budget for the main experiment (no Luna).

Every job under ``results/main`` counts, including later analysis exclusions
and protocol deviations. The cap is checked *before* starting the next job,
so at most one in-flight job can overshoot the global limit.
"""

from __future__ import annotations

import json
from pathlib import Path

from .batch_gates import service_total_tokens

# Provisional; freeze after advisor GO. Not a scientific freeze constant.
DEFAULT_GLOBAL_CANONICAL_TOKEN_BUDGET = 180_000_000
PROJECTED_CANONICAL_TOKENS_CENTRAL = 116_699_505
PROJECTED_CANONICAL_TOKENS_MAX_JOB = 164_500_000


def accumulated_canonical_tokens(results_root: Path) -> int:
    if not results_root.is_dir():
        return 0
    total = 0
    for record_path in results_root.glob("*/record.json"):
        try:
            record = json.loads(record_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        total += service_total_tokens(record)
    return total


def budget_allows_next_job(*, used: int, cap: int) -> bool:
    return used < cap
