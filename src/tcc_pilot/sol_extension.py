"""Sol extension amendment: strata selection, cohort, quota gate, unit expansion."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from .batch_supervisor import BatchUnit
from .main_queue import (
    CONDITIONS,
    MAIN_REPETITIONS,
    RESPONSE_HEADER_CRLF_FAMILY,
    latin_square_conditions,
)

Cohort = Literal["original", "extension"]
ExtensionBlock = Literal["ext1", "ext2"]

DEFAULT_EXTENSION_CONFIG = "config/sol_extension_v1.0.json"
QUOTA_MARGIN_FACTOR = 1.10
QUOTA_MAX_PROJECTED_PCT = 85.0
EXTENSION_CASE_COUNT = 10
EXTENSION_JOBS = 120
BLOCK_CASE_COUNT = 5
BLOCK_JOBS = 60

EXPECTED_EXTENSION_CASE_IDS = (
    "main-case-02",
    "main-case-04",
    "main-case-06",
    "main-case-07",
    "main-case-09",
    "main-case-10",
    "main-case-12",
    "main-case-13",
    "main-case-14",
    "main-case-15",
)
EXPECTED_EXT1_CASE_IDS = EXPECTED_EXTENSION_CASE_IDS[:5]
EXPECTED_EXT2_CASE_IDS = EXPECTED_EXTENSION_CASE_IDS[5:]


def load_sol_extension_config(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def primary_cwe(case: dict[str, Any]) -> str:
    """Canonical primary CWE for Sol extension selection (= freeze expected_cwe_private)."""
    value = case.get("expected_cwe_private")
    if not value:
        raise ValueError(f"case {case.get('id')!r} missing expected_cwe_private")
    return str(value)


def select_extension_case_ids(
    freeze: dict[str, Any],
    *,
    n: int = EXTENSION_CASE_COUNT,
) -> list[str]:
    """Deterministic strata pick: ascending case_id, first uncovered primary_cwe, stop at n."""
    cases = list(freeze.get("cases") or [])
    if not cases:
        raise ValueError("freeze has no cases")
    sol_ids = list((freeze.get("sol_stratification") or {}).get("case_ids") or [])
    if not sol_ids:
        raise ValueError("freeze missing sol_stratification.case_ids")

    by_id = {str(item["id"]): item for item in cases}
    covered = {primary_cwe(by_id[cid]) for cid in sol_ids if cid in by_id}
    excluded = set(RESPONSE_HEADER_CRLF_FAMILY) | set(sol_ids)

    picked: list[str] = []
    for case_id in sorted(by_id):
        if case_id in excluded:
            continue
        cwe = primary_cwe(by_id[case_id])
        if cwe in covered:
            continue
        picked.append(case_id)
        covered.add(cwe)
        if len(picked) >= n:
            break
    if len(picked) != n:
        raise ValueError(f"extension selection expected {n} cases, got {len(picked)}: {picked}")
    return picked


def extension_block_case_ids(case_ids: list[str], block: ExtensionBlock) -> list[str]:
    if len(case_ids) != EXTENSION_CASE_COUNT:
        raise ValueError(f"expected {EXTENSION_CASE_COUNT} extension cases, got {len(case_ids)}")
    if block == "ext1":
        return list(case_ids[:BLOCK_CASE_COUNT])
    if block == "ext2":
        return list(case_ids[BLOCK_CASE_COUNT:])
    raise ValueError(f"unknown extension block: {block}")


def expand_sol_units_for_cases(
    case_ids: list[str],
    *,
    all_case_ids_in_order: list[str],
) -> list[BatchUnit]:
    """Build Sol BatchUnits with the same latin-square rule as the main queue."""
    index_lookup = {case_id: index for index, case_id in enumerate(all_case_ids_in_order)}
    unknown = [cid for cid in case_ids if cid not in index_lookup]
    if unknown:
        raise ValueError(f"cases not in main sample: {unknown}")
    units: list[BatchUnit] = []
    for case_id in case_ids:
        for condition in latin_square_conditions(index_lookup[case_id]):
            for repetition in range(1, MAIN_REPETITIONS + 1):
                units.append(
                    BatchUnit(
                        case_id=case_id,
                        condition=condition,
                        model="sol",
                        repetition=repetition,
                    )
                )
    expected = len(case_ids) * len(CONDITIONS) * MAIN_REPETITIONS
    if len(units) != expected:
        raise ValueError(f"expected {expected} Sol units, got {len(units)}")
    return units


def original_unit_ids_from_queue(queue: list[BatchUnit]) -> frozenset[str]:
    return frozenset(unit.unit_id for unit in queue)


def extension_unit_ids_from_config(
    config: dict[str, Any],
    *,
    all_case_ids_in_order: list[str],
) -> frozenset[str]:
    case_ids = list(config.get("extension_case_ids") or [])
    units = expand_sol_units_for_cases(case_ids, all_case_ids_in_order=all_case_ids_in_order)
    return frozenset(unit.unit_id for unit in units)


def classify_cohort(
    unit_id: str,
    *,
    original_ids: frozenset[str],
    extension_ids: frozenset[str],
) -> Cohort | None:
    """Aggregator rule: frozen queue → original; extension config → extension."""
    in_original = unit_id in original_ids
    in_extension = unit_id in extension_ids
    if in_original and in_extension:
        raise ValueError(f"unit_id in both original and extension sets: {unit_id}")
    if in_original:
        return "original"
    if in_extension:
        return "extension"
    return None


def quota_allows_next_block(
    *,
    uso_atual_pct: float,
    consumo_pct_bloco_anterior: float,
    margin_factor: float = QUOTA_MARGIN_FACTOR,
    max_projected_pct: float = QUOTA_MAX_PROJECTED_PCT,
) -> bool:
    """Reproducible panel gate: current + margin×previous_block <= max."""
    projected = float(uso_atual_pct) + float(margin_factor) * float(consumo_pct_bloco_anterior)
    return projected <= float(max_projected_pct)


def assert_extension_config_matches_algorithm(
    config: dict[str, Any],
    freeze: dict[str, Any],
) -> None:
    selected = select_extension_case_ids(freeze)
    configured = list(config.get("extension_case_ids") or [])
    if selected != configured:
        raise AssertionError(
            f"sol_extension config case_ids {configured} != algorithm {selected}"
        )
    if configured != list(EXPECTED_EXTENSION_CASE_IDS):
        raise AssertionError(
            f"extension case_ids drifted from locked list: {configured}"
        )
    ext1 = list((config.get("extension_blocks") or {}).get("ext1", {}).get("case_ids") or [])
    ext2 = list((config.get("extension_blocks") or {}).get("ext2", {}).get("case_ids") or [])
    if ext1 != list(EXPECTED_EXT1_CASE_IDS) or ext2 != list(EXPECTED_EXT2_CASE_IDS):
        raise AssertionError(f"extension block split mismatch: ext1={ext1} ext2={ext2}")
