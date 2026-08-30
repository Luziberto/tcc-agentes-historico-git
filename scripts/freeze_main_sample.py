#!/usr/bin/env python3
"""Apply scientific freeze to the 30-case main experiment (offline; no model spend)."""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LUNA_TERRA_SOL_PARAMS = {
    "context": "1m",
    "reasoning": "medium",
    "fast": "false",
}

MODEL_PINS = {
    "luna": {"label": "luna", "model_id": "gpt-5.6-luna", "params": dict(LUNA_TERRA_SOL_PARAMS)},
    "terra": {"label": "terra", "model_id": "gpt-5.6-terra", "params": dict(LUNA_TERRA_SOL_PARAMS)},
    "sol": {"label": "sol", "model_id": "gpt-5.6-sol", "params": dict(LUNA_TERRA_SOL_PARAMS)},
}


def git_head() -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def git_dirty() -> bool:
    out = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
    return bool(out.strip())


def enable_main_public_cases() -> int:
    cases_path = ROOT / "cases" / "public" / "cases.json"
    data = json.loads(cases_path.read_text(encoding="utf-8"))
    updated = 0
    for item in data.get("cases", []):
        case_id = str(item.get("id", ""))
        if not case_id.startswith("main-case-"):
            continue
        if not item.get("enabled") or not item.get("counts_toward_article"):
            item["enabled"] = True
            item["counts_toward_article"] = True
            updated += 1
    cases_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return updated


def update_models_json() -> None:
    models_path = ROOT / "config" / "models.json"
    data = json.loads(models_path.read_text(encoding="utf-8"))
    by_label = {str(item["label"]): item for item in data.get("models", [])}
    for label, pin in MODEL_PINS.items():
        item = by_label[label]
        item["model_id"] = pin["model_id"]
        item["params"] = dict(pin["params"])
        item["enabled"] = label == "luna"
        if label == "terra":
            item["use"] = "comparação confirmatória após bloco Luna (360 jobs)"
        if label == "sol":
            item["use"] = "subamostra estratificada confirmatória (60 jobs)"
    models_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def freeze_json(head: str, frozen_at: str, *, harness_git_dirty: bool) -> None:
    freeze_path = ROOT / "config" / "main_sample_freeze_v1.0.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))

    freeze["sample_id"] = "main-confirmatory-n30-v1"
    freeze["experimental_sample_frozen"] = True
    freeze["frozen_at_utc"] = frozen_at
    freeze["readiness"] = "sample_frozen_awaiting_baseline_tag"
    freeze["freeze_authorization"] = {
        "approved_at_utc": frozen_at,
        "approver": "Luziberto Mendes Junior",
        "scope": [
            "30_cases",
            "780_units",
            "luna_terra_sol_models",
            "global_token_budget",
            "sol_stratification",
        ],
        "harness_git_commit_at_freeze": head,
        "ultra_subscribed": True,
        "note": "Advisor GO recorded in MAIN_EXPERIMENT_PREFREEZE_ADVISOR_REPORT.md; first block = 12 Luna jobs of main-case-01.",
    }

    for case in freeze.get("cases", []):
        case["experimental_freeze_ready"] = True
        case["freeze_review_status"] = "approved"

    limits = freeze.setdefault("limits", {})
    limits["global_canonical_token_budget_frozen"] = True
    limits["per_model_budget_reservation_enabled"] = False
    limits["per_model_budget_reservation_status"] = (
        "accepted_at_freeze: single global cap; Sol-last exhaustion risk acknowledged"
    )

    freeze["model_pin"] = {
        **MODEL_PINS["luna"],
        "source": "catalog default variant; Luna/Terra/Sol same family GPT-5.6 with 1m/medium/false",
    }
    freeze["model_pins"] = MODEL_PINS

    env = freeze.setdefault("environment", {})
    env["harness_git_commit"] = head
    env["harness_git_dirty"] = harness_git_dirty

    sol = freeze.setdefault("sol_stratification", {})
    sol["status"] = "frozen_pre_execution"

    queue = freeze.setdefault("execution_queue", {})
    queue["status"] = "frozen"

    rules = freeze.get("exclusion_rules") or []
    freeze["exclusion_rules"] = [
        rule
        for rule in rules
        if "Do not apply git tag" not in rule and "Do not call Luna" not in rule
    ] + [
        "Apply git tag main-experiment-baseline-v1.0 only after this freeze commit is on main.",
        "First paid block: 12 Luna jobs of main-case-01, then human checkpoint.",
    ]

    freeze_path.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")


def freeze_queue_record(head: str, frozen_at: str) -> None:
    queue_path = ROOT / "docs" / "data" / "MAIN_QUEUE_DRAFT_v1.json"
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    queue["status"] = "frozen"
    queue["sample_id"] = "main-confirmatory-n30-v1"
    queue["experimental_sample_frozen"] = True
    queue["frozen_at_utc"] = frozen_at
    queue["harness_git_commit_at_freeze"] = head
    queue_path.write_text(json.dumps(queue, indent=2) + "\n", encoding="utf-8")


def freeze_main_experiment_config() -> None:
    path = ROOT / "config" / "main_experiment.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["global_canonical_token_budget_frozen"] = True
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    dirty_before = git_dirty()
    head = git_head()
    frozen_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    updated_cases = enable_main_public_cases()
    update_models_json()
    freeze_json(head, frozen_at, harness_git_dirty=dirty_before)
    freeze_queue_record(head, frozen_at)
    freeze_main_experiment_config()
    print(f"Scientific freeze applied at {frozen_at}")
    print(f"harness_git_commit={head}")
    print(f"enabled main public cases updated: {updated_cases}")
    print("experimental_sample_frozen=true")


if __name__ == "__main__":
    main()
