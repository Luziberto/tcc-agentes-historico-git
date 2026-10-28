#!/usr/bin/env python3
"""Archive zero-token bridge failures so observational runner can retry the cell."""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def is_bridge_failure(record: dict) -> bool:
    notes = " ".join(str(x) for x in (record.get("notes") or []))
    if "Bridge request failed" in notes or "Connection refused" in notes:
        if int(record.get("service_total_tokens") or 0) == 0:
            return True
    phases = record.get("phases") or []
    if not phases and int(record.get("service_total_tokens") or 0) == 0:
        return True
    if len(phases) == 1 and str(phases[0].get("status")) == "error":
        tok = (phases[0].get("tokens") or {}).get("total_tokens", 0)
        if int(tok or 0) == 0:
            return True
    return False


def main() -> None:
    stamp = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y%m%dT%H%M%S")
    for results_name in ("grok-extend25", "glm-extend25"):
        base = ROOT / "results" / results_name
        if not base.is_dir():
            continue
        dest = base / "archived" / stamp
        moved = 0
        for record_path in base.glob("*/record.json"):
            run_dir = record_path.parent
            if run_dir.parent.name == "archived":
                continue
            try:
                record = json.loads(record_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            if not is_bridge_failure(record):
                continue
            dest.mkdir(parents=True, exist_ok=True)
            target = dest / run_dir.name
            if target.exists():
                continue
            print(f"archive {results_name}/{run_dir.name}")
            shutil.move(str(run_dir), str(target))
            moved += 1
        print(f"{results_name}: {moved} pastas arquivadas", flush=True)


if __name__ == "__main__":
    main()
