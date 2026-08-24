"""Deterministic 180-unit queue for the main confirmatory experiment."""

from __future__ import annotations

import json
from pathlib import Path

from .batch_supervisor import BatchUnit

CONDITIONS = ("A", "B", "C", "D")
MAIN_CASE_COUNT = 15
MAIN_REPETITIONS = 3
UNITS_PER_CASE = len(CONDITIONS) * MAIN_REPETITIONS  # 12
UNITS_PER_CONDITION = MAIN_CASE_COUNT * MAIN_REPETITIONS  # 45
UNITS_PER_REPETITION = MAIN_CASE_COUNT * len(CONDITIONS)  # 60
MAIN_UNIT_COUNT = MAIN_CASE_COUNT * UNITS_PER_CASE  # 180 = 15×4×3, never 15×180
PILOT_CASE_IDS = frozenset({"real-case-01", "real-case-02", "real-case-03", "toy-path-policy"})
BLOCKED_PACKAGES = frozenset({"pyjwt", "bleach", "webob"})
BLOCKED_CVES = frozenset({"CVE-2022-29217", "CVE-2018-7753", "CVE-2024-42353"})
BLOCKED_GHSA = frozenset(
    {"GHSA-ffqj-6fqr-9h24", "GHSA-m9mq-p2f9-cfqv", "GHSA-mg3v-6m49-jhp3"}
)
FORBIDDEN_CONDITIONS = frozenset({"auto", "AUTO", "Auto"})


def latin_square_conditions(case_index: int) -> list[str]:
    """Rotate A–D by case index (latin_square_by_case)."""
    n = len(CONDITIONS)
    offset = case_index % n
    return [CONDITIONS[(offset + i) % n] for i in range(n)]


def expand_main_units(
    case_ids: list[str],
    *,
    repetitions: int = MAIN_REPETITIONS,
    model: str = "luna",
) -> list[BatchUnit]:
    if len(case_ids) != MAIN_CASE_COUNT:
        raise ValueError(f"main sample must have {MAIN_CASE_COUNT} cases, got {len(case_ids)}")
    overlap = PILOT_CASE_IDS.intersection(case_ids)
    if overlap:
        raise ValueError(f"pilot cases cannot enter the main sample: {sorted(overlap)}")
    units: list[BatchUnit] = []
    for index, case_id in enumerate(case_ids):
        for condition in latin_square_conditions(index):
            for repetition in range(1, repetitions + 1):
                units.append(
                    BatchUnit(
                        case_id=case_id,
                        condition=condition,
                        model=model,
                        repetition=repetition,
                    )
                )
    if len(units) != MAIN_UNIT_COUNT:
        raise ValueError(f"expected {MAIN_UNIT_COUNT} units, got {len(units)}")
    validate_queue_invariants(units)
    return units


def load_main_queue(freeze_path: Path) -> list[BatchUnit]:
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    design = freeze.get("design") or {}
    raw_units = design.get("execution_units")
    if raw_units:
        units = [
            BatchUnit(
                case_id=str(item["case_id"]),
                condition=str(item["condition"]),
                model=str(item.get("model") or design.get("model") or "luna"),
                repetition=int(item.get("repetition") or 1),
            )
            for item in raw_units
        ]
        if len(units) != MAIN_UNIT_COUNT:
            raise ValueError(
                f"main freeze execution_units must have {MAIN_UNIT_COUNT} entries, got {len(units)}"
            )
        ids = [str(item["id"]) for item in freeze.get("cases") or []]
        overlap = PILOT_CASE_IDS.intersection(ids)
        if overlap:
            raise ValueError(f"pilot cases cannot enter the main sample: {sorted(overlap)}")
        assert_pilot_cases_blocked(freeze)
        validate_queue_invariants(units)
        return units
    case_ids = [str(item["id"]) for item in freeze.get("cases") or []]
    return expand_main_units(
        case_ids,
        repetitions=int(design.get("experimental_repetitions") or MAIN_REPETITIONS),
        model=str(design.get("model") or "luna"),
    )


def remaining_main_queue(
    queue: list[BatchUnit],
    *,
    from_index: int = 0,
) -> list[BatchUnit]:
    if from_index < 0 or from_index > len(queue):
        raise ValueError(f"from_index out of range: {from_index}")
    return list(queue[from_index:])


def first_case_units(queue: list[BatchUnit]) -> list[BatchUnit]:
    if not queue:
        return []
    first = queue[0].case_id
    return [unit for unit in queue if unit.case_id == first]


def units_as_dicts(units: list[BatchUnit]) -> list[dict[str, str | int]]:
    return [
        {
            "unit_id": unit.unit_id,
            "case_id": unit.case_id,
            "condition": unit.condition,
            "model": unit.model,
            "repetition": unit.repetition,
        }
        for unit in units
    ]


def dry_run_ids(units: list[BatchUnit]) -> list[str]:
    validate_queue_invariants(units)
    ids = [unit.unit_id for unit in units]
    if len(set(ids)) != MAIN_UNIT_COUNT:
        raise ValueError("dry-run exigiu 180 IDs únicos")
    return ids


def validate_queue_invariants(units: list[BatchUnit]) -> None:
    if len(units) != MAIN_UNIT_COUNT:
        raise ValueError(
            f"fila deve ter {MAIN_UNIT_COUNT} unidades (15 casos × 4 condições × 3 reps), "
            f"got {len(units)}"
        )
    ids = [unit.unit_id for unit in units]
    if len(set(ids)) != MAIN_UNIT_COUNT:
        raise ValueError("IDs da fila principal não são únicos")
    from collections import Counter

    cases = Counter(unit.case_id for unit in units)
    conditions = Counter(unit.condition for unit in units)
    repetitions = Counter(unit.repetition for unit in units)
    if any(cond in FORBIDDEN_CONDITIONS or cond.lower() == "auto" for cond in conditions):
        raise ValueError("condição auto é proibida")
    if set(conditions) != set(CONDITIONS):
        raise ValueError(f"condições devem ser exatamente A–D, got {sorted(conditions)}")
    if any(count != UNITS_PER_CASE for count in cases.values()) or len(cases) != MAIN_CASE_COUNT:
        raise ValueError(f"esperado {UNITS_PER_CASE} unidades por caso")
    if any(count != UNITS_PER_CONDITION for count in conditions.values()):
        raise ValueError(f"esperado {UNITS_PER_CONDITION} unidades por condição")
    if set(repetitions) != {1, 2, 3} or any(
        count != UNITS_PER_REPETITION for count in repetitions.values()
    ):
        raise ValueError(f"esperado {UNITS_PER_REPETITION} unidades por repetição")


def collect_identity_tokens(blob: object) -> set[str]:
    tokens: set[str] = set()
    if isinstance(blob, dict):
        for value in blob.values():
            tokens.update(collect_identity_tokens(value))
    elif isinstance(blob, list):
        for item in blob:
            tokens.update(collect_identity_tokens(item))
    else:
        text = str(blob or "").strip()
        if text:
            tokens.add(text.lower())
    return tokens


def blocked_pilot_identities(freeze: dict) -> list[str]:
    """Reject PyJWT / Bleach / WebOb by case id, package name, CVE or GHSA."""
    tokens = collect_identity_tokens(freeze.get("cases") or [])
    tokens.update(collect_identity_tokens(freeze.get("design", {}).get("execution_units") or []))
    hits: list[str] = []
    for package in BLOCKED_PACKAGES:
        if package in tokens:
            hits.append(package)
    for cve in BLOCKED_CVES:
        if cve.lower() in tokens:
            hits.append(cve)
    for ghsa in BLOCKED_GHSA:
        if ghsa.lower() in tokens:
            hits.append(ghsa)
    for case_id in ("real-case-01", "real-case-02", "real-case-03"):
        if case_id in tokens:
            hits.append(case_id)
    return sorted(set(hits))


def assert_pilot_cases_blocked(freeze: dict) -> None:
    hits = blocked_pilot_identities(freeze)
    if hits:
        raise ValueError(
            "amostra principal não pode incluir PyJWT/Bleach/WebOb "
            f"(nem CVE/pacote/GHSA do piloto): {hits}"
        )


def sample_is_scientifically_frozen(freeze: dict) -> bool:
    if not freeze.get("experimental_sample_frozen"):
        return False
    cases = freeze.get("cases") or []
    if len(cases) != MAIN_CASE_COUNT:
        return False
    for item in cases:
        if str(item.get("semantic_case_verdict")) != "GO":
            return False
        if str(item.get("experimental_freeze_readiness")) != "GO":
            return False
        if not item.get("package_content_sha256"):
            return False
        if not item.get("vulnerable_image_id") or not item.get("fixed_image_id"):
            return False
    return True


def assert_main_queue_executable(freeze: dict) -> None:
    assert_pilot_cases_blocked(freeze)
    if not sample_is_scientifically_frozen(freeze):
        raise RuntimeError(
            "fila draft: experimental_sample_frozen=false ou 15 casos ainda não são GO "
            "com hashes/imagens. Recusado — nenhum gasto Luna."
        )
