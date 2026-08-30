#!/usr/bin/env python3
"""Rebuild draft freeze JSON with 30 GO cases and 780 execution units. Does not freeze."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tcc_pilot.main_queue import (  # noqa: E402
    DEFAULT_SOL_CASE_IDS,
    MAIN_UNIT_COUNT,
    expand_full_main_queue,
    units_as_dicts,
)

spec = importlib.util.spec_from_file_location(
    "recompute_clean_hashes", ROOT / "scripts" / "recompute_clean_hashes.py"
)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)
CASE_METAS = mod.CASE_METAS


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def case_entry(case_id: str) -> dict:
    meta = CASE_METAS[case_id]
    pkg = json.loads((ROOT / "cases" / "private" / case_id / "PACKAGE_HASH.json").read_text())
    preflight_path = ROOT / "cases" / "private" / case_id / "CANONICAL_PREFLIGHT.json"
    return {
        "id": case_id,
        "opaque": True,
        "language": "python",
        "expected_cwe_private": meta["cwe_primary"],
        "package_dir": f"cases/private/{case_id}/",
        "package_content_sha256": pkg["package_content_sha256"],
        "audit_report": f"docs/MAIN_CASE_{case_id.split('-')[-1]}_AUDIT.md",
        "vulnerable_commit": meta["v_commit"],
        "fixed_commit": meta["f_commit"],
        "vulnerable_image": f"tcc-pilot/{case_id}:vulnerable",
        "fixed_image": f"tcc-pilot/{case_id}:fixed",
        "vulnerable_image_id": meta["v_image_id"],
        "fixed_image_id": meta["f_image_id"],
        "semantic_case_verdict": "GO",
        "experimental_freeze_readiness": "GO",
        "experimental_freeze_ready": False,
        "note": f"Canonical preflight PASS (1 CPU / 1 GB / 128 PIDs). {meta.get('cwe_note', '')}",
        "preflight_evidence_file": f"cases/private/{case_id}/CANONICAL_PREFLIGHT.json",
        "preflight_evidence_sha256": file_sha256(preflight_path),
    }


def main() -> None:
    freeze_path = ROOT / "config" / "main_sample_freeze_v1.0.json"
    freeze = json.loads(freeze_path.read_text())
    case_ids = [f"main-case-{i:02d}" for i in range(1, 31)]
    missing = [cid for cid in case_ids if cid not in CASE_METAS]
    if missing:
        raise SystemExit(f"CASE_METAS missing: {missing}")
    freeze["sample_id"] = "main-confirmatory-n30-v1-draft"
    freeze["experimental_sample_frozen"] = False
    freeze["frozen_at_utc"] = None
    freeze["readiness"] = "infrastructure_ready_sample_pending"
    freeze["cases"] = [case_entry(cid) for cid in case_ids]
    units = expand_full_main_queue(case_ids, DEFAULT_SOL_CASE_IDS)
    if len(units) != MAIN_UNIT_COUNT:
        raise SystemExit(f"expected {MAIN_UNIT_COUNT} units, got {len(units)}")
    freeze["sol_stratification"] = {
        "status": "draft_pre_freeze",
        "n": 5,
        "case_ids": list(DEFAULT_SOL_CASE_IDS),
        "rationale": {
            "main-case-01": "CWE-295 TLS/network stratum (urllib3)",
            "main-case-22": "CWE-89 injection stratum (Django)",
            "main-case-23": "CWE-444 protocol/smuggling stratum (Gunicorn)",
            "main-case-25": "CWE-327 cryptography stratum (python-jose)",
            "main-case-28": "CWE-20/CWE-502 deserialization stratum (PyYAML)",
        },
        "exclusions": {
            "response_header_crlf": "Bottle (18) and Uvicorn (30) are mutually exclusive for Sol; neither selected."
        },
        "jobs": 60,
    }
    freeze["design"]["model"] = "luna"
    freeze["design"]["models"] = ["luna", "terra", "sol"]
    freeze["design"]["experimental_repetitions"] = 3
    freeze["design"]["counterbalancing"] = "latin_square_by_case"
    freeze["design"]["unit_count"] = MAIN_UNIT_COUNT
    freeze["design"]["units_per_case_luna_terra"] = 12
    freeze["design"]["units_per_sol_case"] = 36
    freeze["design"]["layout"] = "360 Luna, then 360 Terra, then 60 Sol"
    freeze["design"]["execution_units"] = units_as_dicts(units)
    freeze["limits"]["global_canonical_token_budget"] = 780_000_000
    freeze["limits"]["global_canonical_token_budget_frozen"] = False
    freeze["limits"]["projected_canonical_tokens"] = 505_698_185
    freeze["limits"]["projected_canonical_tokens_note"] = (
        "Scaled from the 180-job Luna central projection (116699505 × 780/180). Draft only."
    )
    freeze["first_authorized_unit"]["note"] = (
        "Authorized only after sample freeze (hashes/oracles) and advisor GO. "
        "First checkpoint = 12 Luna jobs of main-case-01, then remaining 768."
    )
    freeze["exclusion_rules"] = [
        "Harness/infrastructure failures stop the queue (protocol anomaly).",
        "Valid model failure does not stop the queue.",
        "Pilot cases and the 12 methodological units are excluded from the 780.",
        "Do not apply git tag main-experiment-baseline-v1.0 until experimental_sample_frozen=true.",
        "Do not call Luna, Terra or Sol until freeze + Ultra + first-block GO.",
    ]
    freeze_path.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {freeze_path} with {len(freeze['cases'])} cases and {len(units)} units")
    print("experimental_sample_frozen=", freeze["experimental_sample_frozen"])


if __name__ == "__main__":
    main()
