#!/usr/bin/env python3
"""Add prefreeze evidence references (preflight_evidence_sha256 and prefreeze_report_sha256) to config/main_sample_freeze_v1.0.json
without creating circular dependencies.
"""

import hashlib
import json
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent

def update_freeze_with_evidence():
    report_path = WORKSPACE_ROOT / "docs" / "data" / "MAIN_SAMPLE_PREFREEZE_REPORT.json"
    report_bytes = report_path.read_bytes()
    report_sha256 = hashlib.sha256(report_bytes).hexdigest()
    
    freeze_path = WORKSPACE_ROOT / "config" / "main_sample_freeze_v1.0.json"
    with open(freeze_path, "r", encoding="utf-8") as f:
        freeze_data = json.load(f)
        
    freeze_data["prefreeze_validation_report"] = "docs/data/MAIN_SAMPLE_PREFREEZE_REPORT.json"
    freeze_data["prefreeze_validation_report_sha256"] = report_sha256
    
    for case_entry in freeze_data.get("cases", []):
        cid = case_entry["id"]
        preflight_file = WORKSPACE_ROOT / "cases" / "private" / cid / "CANONICAL_PREFLIGHT.json"
        if preflight_file.exists():
            pf_bytes = preflight_file.read_bytes()
            pf_sha256 = hashlib.sha256(pf_bytes).hexdigest()
            case_entry["preflight_evidence_file"] = f"cases/private/{cid}/CANONICAL_PREFLIGHT.json"
            case_entry["preflight_evidence_sha256"] = pf_sha256
            
    with open(freeze_path, "w", encoding="utf-8") as f:
        json.dump(freeze_data, f, indent=2)
        
    print(f"Updated {freeze_path} with prefreeze_report_sha256 ({report_sha256}) and individual case preflight evidence hashes.")

if __name__ == "__main__":
    update_freeze_with_evidence()
