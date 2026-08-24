#!/usr/bin/env python3
"""Apply formal human validation to all 15 cases manifests.
"""

import json
from pathlib import Path

def apply_validation():
    workspace_root = Path(__file__).resolve().parent.parent
    for i in range(1, 16):
        case_id = f"main-case-{i:02d}"
        manifest_path = workspace_root / "cases" / "private" / case_id / "manifest.json"
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        data["experimental_freeze_ready"] = True
        data["freeze_review_status"] = "approved"
        data["status"] = "GO_package_approved_ready_for_freeze"
        
        data.setdefault("packaging_assistance", {})["human_validation"] = True
        
        data["human_validation"] = {
            "reviewer": "Luziberto Mendes Junior",
            "reviewed_at": "2026-08-24T17:00:00Z",
            "reviewed_git_commit": "5253bf7e395f0fd1b535f1746f3c00c295dfc7e0",
            "scope": [
                "oracle",
                "V_F_provenance",
                "functional_suite",
                "isolation",
                "non_leakage"
            ]
        }
        
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            
        print(f"Applied human validation to {case_id}")

if __name__ == "__main__":
    apply_validation()
