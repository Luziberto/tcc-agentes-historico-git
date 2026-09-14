"""Deterministic 780-unit queue for the main confirmatory experiment.

Layout (sequential, never auto-retry):
- Luna: 30 cases × 4 conditions × 3 reps = 360
- Terra: 30 cases × 4 conditions × 3 reps = 360
- Sol: 5 stratified cases × 4 conditions × 3 reps = 60
Total: 780. First checkpoint remains the 12 Luna jobs of the first case.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .batch_supervisor import BatchUnit

CONDITIONS = ("A", "B", "C", "D")
MAIN_CASE_COUNT = 30
SOL_CASE_COUNT = 5
MAIN_REPETITIONS = 3
UNITS_PER_CASE_PER_MODEL = len(CONDITIONS) * MAIN_REPETITIONS  # 12
UNITS_PER_CASE = UNITS_PER_CASE_PER_MODEL  # alias: first-case Luna checkpoint
LUNA_TERRA_UNIT_COUNT = MAIN_CASE_COUNT * UNITS_PER_CASE_PER_MODEL  # 360
SOL_UNIT_COUNT = SOL_CASE_COUNT * UNITS_PER_CASE_PER_MODEL  # 60
MAIN_UNIT_COUNT = LUNA_TERRA_UNIT_COUNT * 2 + SOL_UNIT_COUNT  # 780
LUNA_UNITS_PER_CONDITION = MAIN_CASE_COUNT * MAIN_REPETITIONS  # 90
SOL_UNITS_PER_CONDITION = SOL_CASE_COUNT * MAIN_REPETITIONS  # 15
UNITS_PER_CONDITION = LUNA_UNITS_PER_CONDITION * 2 + SOL_UNITS_PER_CONDITION  # 195
LUNA_UNITS_PER_REPETITION = MAIN_CASE_COUNT * len(CONDITIONS)  # 120
SOL_UNITS_PER_REPETITION = SOL_CASE_COUNT * len(CONDITIONS)  # 20
UNITS_PER_REPETITION = LUNA_UNITS_PER_REPETITION * 2 + SOL_UNITS_PER_REPETITION  # 260
PILOT_CASE_IDS = frozenset({"real-case-01", "real-case-02", "real-case-03", "toy-path-policy"})
BLOCKED_PACKAGES = frozenset({"pyjwt", "bleach", "webob"})
BLOCKED_CVES = frozenset({"CVE-2022-29217", "CVE-2018-7753", "CVE-2024-42353"})
BLOCKED_GHSA = frozenset(
    {"GHSA-ffqj-6fqr-9h24", "GHSA-m9mq-p2f9-cfqv", "GHSA-mg3v-6m49-jhp3"}
)
FORBIDDEN_CONDITIONS = frozenset({"auto", "AUTO", "Auto"})
DEFAULT_SOL_CASE_IDS = (
    "main-case-01",  # CWE-295 TLS hostname / network
    "main-case-22",  # CWE-89 SQL injection
    "main-case-23",  # CWE-444 request smuggling
    "main-case-25",  # CWE-327 algorithm confusion
    "main-case-28",  # CWE-20 / CWE-502 deserialization
)
RESPONSE_HEADER_CRLF_FAMILY = frozenset({"main-case-18", "main-case-30"})


def latin_square_conditions(case_index: int) -> list[str]:
    """Rotate A–D by case index (latin_square_by_case)."""
    n = len(CONDITIONS)
    offset = case_index % n
    return [CONDITIONS[(offset + i) % n] for i in range(n)]


def _units_for_model(case_ids: list[str], *, model: str, case_index_lookup: dict[str, int]) -> list[BatchUnit]:
    units: list[BatchUnit] = []
    for case_id in case_ids:
        for condition in latin_square_conditions(case_index_lookup[case_id]):
            for repetition in range(1, MAIN_REPETITIONS + 1):
                units.append(
                    BatchUnit(
                        case_id=case_id,
                        condition=condition,
                        model=model,
                        repetition=repetition,
                    )
                )
    return units


def expand_main_units(
    case_ids: list[str],
    *,
    repetitions: int = MAIN_REPETITIONS,
    model: str = "luna",
) -> list[BatchUnit]:
    """Expand a single model over the full 30-case sample (360 units)."""
    if repetitions != MAIN_REPETITIONS:
        raise ValueError(f"experimental_repetitions must be {MAIN_REPETITIONS}")
    if len(case_ids) != MAIN_CASE_COUNT:
        raise ValueError(f"main sample must have {MAIN_CASE_COUNT} cases, got {len(case_ids)}")
    overlap = PILOT_CASE_IDS.intersection(case_ids)
    if overlap:
        raise ValueError(f"pilot cases cannot enter the main sample: {sorted(overlap)}")
    index_lookup = {case_id: index for index, case_id in enumerate(case_ids)}
    units = _units_for_model(case_ids, model=model, case_index_lookup=index_lookup)
    if len(units) != LUNA_TERRA_UNIT_COUNT:
        raise ValueError(f"expected {LUNA_TERRA_UNIT_COUNT} units for model {model}, got {len(units)}")
    return units


def expand_full_main_queue(
    case_ids: list[str],
    sol_case_ids: list[str] | tuple[str, ...],
) -> list[BatchUnit]:
    if len(case_ids) != MAIN_CASE_COUNT:
        raise ValueError(f"main sample must have {MAIN_CASE_COUNT} cases, got {len(case_ids)}")
    if len(sol_case_ids) != SOL_CASE_COUNT or len(set(sol_case_ids)) != SOL_CASE_COUNT:
        raise ValueError(f"Sol subsample must have {SOL_CASE_COUNT} unique cases")
    unknown = [cid for cid in sol_case_ids if cid not in case_ids]
    if unknown:
        raise ValueError(f"Sol cases not in main sample: {unknown}")
    if len(RESPONSE_HEADER_CRLF_FAMILY.intersection(sol_case_ids)) > 1:
        raise ValueError("Sol subsample cannot include both Bottle and Uvicorn (response_header_crlf)")
    overlap = PILOT_CASE_IDS.intersection(case_ids)
    if overlap:
        raise ValueError(f"pilot cases cannot enter the main sample: {sorted(overlap)}")
    index_lookup = {case_id: index for index, case_id in enumerate(case_ids)}
    units = (
        _units_for_model(case_ids, model="luna", case_index_lookup=index_lookup)
        + _units_for_model(case_ids, model="terra", case_index_lookup=index_lookup)
        + _units_for_model(list(sol_case_ids), model="sol", case_index_lookup=index_lookup)
    )
    validate_queue_invariants(units, sol_case_ids=list(sol_case_ids))
    return units


def load_main_queue(freeze_path: Path) -> list[BatchUnit]:
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    design = freeze.get("design") or {}
    raw_units = design.get("execution_units")
    case_ids = [str(item["id"]) for item in freeze.get("cases") or []]
    sol_ids = list(
        (freeze.get("sol_stratification") or {}).get("case_ids") or DEFAULT_SOL_CASE_IDS
    )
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
        overlap = PILOT_CASE_IDS.intersection(case_ids)
        if overlap:
            raise ValueError(f"pilot cases cannot enter the main sample: {sorted(overlap)}")
        assert_pilot_cases_blocked(freeze)
        validate_queue_invariants(units, sol_case_ids=sol_ids)
        return units
    return expand_full_main_queue(case_ids, sol_ids)


def remaining_main_queue(
    queue: list[BatchUnit],
    *,
    from_index: int = 0,
) -> list[BatchUnit]:
    if from_index < 0 or from_index > len(queue):
        raise ValueError(f"from_index out of range: {from_index}")
    return list(queue[from_index:])


def remaining_luna_after_first_case(queue: list[BatchUnit]) -> list[BatchUnit]:
    """Luna jobs for cases 02–30 after the 12-job checkpoint of case 01 (348 units)."""
    segment = list(queue[UNITS_PER_CASE:LUNA_TERRA_UNIT_COUNT])
    if len(segment) != LUNA_TERRA_UNIT_COUNT - UNITS_PER_CASE:
        raise ValueError("segmento Luna pós-checkpoint incompleto")
    if any(unit.model != "luna" for unit in segment):
        raise ValueError("segmento Luna pós-checkpoint contém modelo diferente de luna")
    return segment


def terra_segment(queue: list[BatchUnit]) -> list[BatchUnit]:
    """All 360 Terra jobs (after the 360 Luna prefix; before Sol)."""
    segment = list(queue[LUNA_TERRA_UNIT_COUNT : LUNA_TERRA_UNIT_COUNT * 2])
    if len(segment) != LUNA_TERRA_UNIT_COUNT:
        raise ValueError("segmento Terra incompleto")
    if any(unit.model != "terra" for unit in segment):
        raise ValueError("segmento Terra contém modelo diferente de terra")
    return segment


def sol_segment(queue: list[BatchUnit]) -> list[BatchUnit]:
    """All 60 Sol jobs (after Luna+Terra; end of the frozen 780-queue)."""
    start = LUNA_TERRA_UNIT_COUNT * 2
    segment = list(queue[start : start + SOL_UNIT_COUNT])
    if len(segment) != SOL_UNIT_COUNT:
        raise ValueError("segmento Sol incompleto")
    if any(unit.model != "sol" for unit in segment):
        raise ValueError("segmento Sol contém modelo diferente de sol")
    return segment


def luna_prefix(queue: list[BatchUnit]) -> list[BatchUnit]:
    """First 360 Luna jobs of the main queue."""
    segment = list(queue[:LUNA_TERRA_UNIT_COUNT])
    if len(segment) != LUNA_TERRA_UNIT_COUNT or any(unit.model != "luna" for unit in segment):
        raise ValueError("prefixo Luna incompleto ou inválido")
    return segment


def first_case_units(queue: list[BatchUnit]) -> list[BatchUnit]:
    """First checkpoint: 12 Luna jobs of the first case only (not Terra/Sol)."""
    if not queue:
        return []
    first_case = queue[0].case_id
    first_model = queue[0].model
    return [unit for unit in queue if unit.case_id == first_case and unit.model == first_model]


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
    sol_ids = sorted({unit.case_id for unit in units if unit.model == "sol"})
    validate_queue_invariants(units, sol_case_ids=sol_ids)
    ids = [unit.unit_id for unit in units]
    if len(set(ids)) != MAIN_UNIT_COUNT:
        raise ValueError("dry-run exigiu 780 IDs únicos")
    return ids


def validate_queue_invariants(
    units: list[BatchUnit],
    *,
    sol_case_ids: list[str] | None = None,
) -> None:
    if len(units) != MAIN_UNIT_COUNT:
        raise ValueError(
            f"fila deve ter {MAIN_UNIT_COUNT} unidades "
            "(30×4×3 Luna + 30×4×3 Terra + 5×4×3 Sol), "
            f"got {len(units)}"
        )
    ids = [unit.unit_id for unit in units]
    if len(set(ids)) != MAIN_UNIT_COUNT:
        raise ValueError("IDs da fila principal não são únicos")
    cases = Counter(unit.case_id for unit in units)
    conditions = Counter(unit.condition for unit in units)
    repetitions = Counter(unit.repetition for unit in units)
    models = Counter(unit.model for unit in units)
    if any(cond in FORBIDDEN_CONDITIONS or cond.lower() == "auto" for cond in conditions):
        raise ValueError("condição auto é proibida")
    if set(conditions) != set(CONDITIONS):
        raise ValueError(f"condições devem ser exatamente A–D, got {sorted(conditions)}")
    if set(models) != {"luna", "terra", "sol"}:
        raise ValueError(f"modelos devem ser luna, terra e sol, got {sorted(models)}")
    if models["luna"] != LUNA_TERRA_UNIT_COUNT or models["terra"] != LUNA_TERRA_UNIT_COUNT:
        raise ValueError("esperado 360 unidades Luna e 360 Terra")
    if models["sol"] != SOL_UNIT_COUNT:
        raise ValueError("esperado 60 unidades Sol")
    if len(cases) != MAIN_CASE_COUNT:
        raise ValueError(f"esperado {MAIN_CASE_COUNT} casos na fila")
    expected_sol = set(sol_case_ids or DEFAULT_SOL_CASE_IDS)
    sol_cases = {unit.case_id for unit in units if unit.model == "sol"}
    if sol_cases != expected_sol:
        raise ValueError(f"casos Sol divergentes: {sorted(sol_cases)}")
    for case_id, count in cases.items():
        expected = 36 if case_id in expected_sol else 24
        if count != expected:
            raise ValueError(f"{case_id}: esperado {expected} unidades, got {count}")
    if any(count != UNITS_PER_CONDITION for count in conditions.values()):
        raise ValueError(f"esperado {UNITS_PER_CONDITION} unidades por condição")
    if set(repetitions) != {1, 2, 3} or any(
        count != UNITS_PER_REPETITION for count in repetitions.values()
    ):
        raise ValueError(f"esperado {UNITS_PER_REPETITION} unidades por repetição")
    luna_prefix = [unit for unit in units if unit.model == "luna"]
    if len(luna_prefix) != LUNA_TERRA_UNIT_COUNT or any(u.model != "luna" for u in units[:LUNA_TERRA_UNIT_COUNT]):
        raise ValueError("os 360 primeiros jobs devem ser Luna")
    terra_slice = units[LUNA_TERRA_UNIT_COUNT : LUNA_TERRA_UNIT_COUNT * 2]
    if any(u.model != "terra" for u in terra_slice):
        raise ValueError("o bloco Terra deve seguir o bloco Luna")
    if any(u.model != "sol" for u in units[LUNA_TERRA_UNIT_COUNT * 2 :]):
        raise ValueError("o bloco Sol deve ser o último")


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
            "fila draft: experimental_sample_frozen=false ou 30 casos ainda não são GO "
            "com hashes/imagens. Recusado — nenhum gasto Luna/Terra/Sol."
        )
